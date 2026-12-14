"""Tests for helpers that take a Comlink client, run against mocked HTTP.

Every client-backed helper is exercised three ways through the ``run`` fixture: the sync
client, the async client passed to the sync-named helper (which dispatches to the async
implementation and returns an awaitable), and the explicit ``async_`` twin. Data shaping is
covered by the pure-helper tests in test_helpers.py; these tests pin the wiring. Where a check runs
in a function that both implementations share, its branches are walked with the sync client and one
row per async entry point shows that the async implementation reaches it too.
"""

from __future__ import annotations

import base64
import inspect
import io
import json
import re
import zipfile
from collections.abc import Awaitable, Callable
from typing import Any

import pytest

import swgoh_comlink.helpers as helpers
from swgoh_comlink import SwgohComlink, SwgohComlinkAsync
from swgoh_comlink._http import httpx
from swgoh_comlink.exceptions import SwgohComlinkValueError
from tests.http_mock import HTTPMock
from tests.unit.support import URL

LEADERBOARD_URL = f"{URL}/getLeaderboard"

_GAC_EVENT = {
    "id": "CHAMPIONSHIPS_GRAND_ARENA_GA2_EVENT_SEASON_55",
    "type": 10,
    "instance": [{"id": "SEASON_55_INSTANCE"}],
}
_EVENT_INSTANCE = "CHAMPIONSHIPS_GRAND_ARENA_GA2_EVENT_SEASON_55:SEASON_55_INSTANCE"
_METADATA = {"latestGamedataVersion": "g1", "latestLocalizationBundleVersion": "loc-v1"}

Run = Callable[..., Awaitable[Any]]


def _payloads(http_mock: HTTPMock, url: str) -> list[dict[str, Any]]:
    return [json.loads(request.content)["payload"] for request in http_mock.get_requests(url=url)]


# ── _gac ─────────────────────────────────────────────────────────────────


async def test_get_current_gac_event_picks_the_gac_event(run: Run, http_mock: HTTPMock):
    http_mock.add_response(json={"gameEvent": [{"type": 5}, _GAC_EVENT]})

    assert await run("get_current_gac_event") == _GAC_EVENT


async def test_get_current_gac_event_skips_events_without_a_type(run: Run, http_mock: HTTPMock):
    http_mock.add_response(json={"gameEvent": [{"id": "no-type"}, {"type": None}, _GAC_EVENT]})

    assert await run("get_current_gac_event") == _GAC_EVENT


@pytest.mark.parametrize(
    ("events", "expected"),
    [
        pytest.param([{"type": 5}, {"type": "10", "id": "g"}], {"type": "10", "id": "g"}, id="numeric-string"),
        # enums=True sends the GameEventType member name instead of 10.
        *(
            pytest.param(
                [{"type": "SEASON"}, {"type": "CONQUEST_EVENT"}, {"id": "GAC_SEASON", "type": event_type}],
                {"id": "GAC_SEASON", "type": event_type},
                id=name,
            )
            for name, event_type in [
                ("enum-name", "TERRITORY_TOURNAMENT_EVENT"),
                ("type-prefixed-enum-name", "GAMEEVENTTYPE_TERRITORYTOURNAMENTEVENT"),
            ]
        ),
    ],
)
def test_get_current_gac_event_reads_every_spelling_of_the_type(
    http_mock: HTTPMock, events: list[dict[str, Any]], expected: dict[str, Any]
):
    http_mock.add_response(json={"gameEvent": events})
    with SwgohComlink(url=URL) as client:
        assert helpers.get_current_gac_event(client) == expected


@pytest.mark.parametrize(
    "events",
    [
        pytest.param([{"id": "no-type"}, {"type": 5}], id="no-type-and-another-number"),
        pytest.param([{"type": "SEASON"}, {"type": "TERRITORY_WAR_EVENT"}, {"type": True}], id="other-names-and-bool"),
    ],
)
def test_get_current_gac_event_reports_none_found(http_mock: HTTPMock, events: list[dict[str, Any]]):
    http_mock.add_response(json={"gameEvent": events})
    with SwgohComlink(url=URL) as client, pytest.raises(SwgohComlinkValueError, match="No active GAC"):
        helpers.get_current_gac_event(client)


@pytest.mark.parametrize(
    ("helper", "kwargs"),
    [
        pytest.param("get_current_gac_event", {}, id="current-event"),
        pytest.param("get_gac_brackets", {"league": "kyber"}, id="brackets"),
    ],
)
async def test_gac_helpers_without_a_gac_event_raise(
    run: Run, http_mock: HTTPMock, helper: str, kwargs: dict[str, str]
):
    http_mock.add_response(json={"gameEvent": [{"type": 5}]})

    with pytest.raises(SwgohComlinkValueError, match="No active GAC"):
        await run(helper, **kwargs)


# One function names the event for both the sync and the async scan, so each way an event can be unnameable is a
# sync row. The two async rows show that each async entry point names the event the same way, before any bracket
# request.
@pytest.mark.parametrize(
    ("run", "event"),
    [
        pytest.param("sync", {"id": "SEASON", "type": 10}, id="sync-no-instance-key"),
        pytest.param("sync", {"id": "SEASON", "type": 10, "instance": []}, id="sync-no-instances"),
        pytest.param("sync", {"id": "SEASON", "type": 10, "instance": [{}]}, id="sync-instance-without-an-id"),
        pytest.param("sync", {"type": 10, "instance": [{"id": "INSTANCE"}]}, id="sync-event-without-an-id"),
        pytest.param("async", {"id": "SEASON", "type": 10}, id="async-no-instance-key"),
        pytest.param("async-twin", {"type": 10, "instance": [{"id": "INSTANCE"}]}, id="async-twin-event-without-an-id"),
    ],
    indirect=["run"],
)
async def test_get_gac_brackets_rejects_an_event_it_cannot_name(run: Run, http_mock: HTTPMock, event: dict[str, Any]):
    http_mock.add_response(url=f"{URL}/getEvents", json={"gameEvent": [event]})

    with pytest.raises(SwgohComlinkValueError, match="GAC event has no"):
        await run("get_gac_brackets", league="kyber")

    assert http_mock.get_requests(url=LEADERBOARD_URL) == []


def _players(index: int) -> list[dict[str, str]]:
    return [{"name": f"P{index}"}]


@pytest.mark.parametrize("limit", [0, 5])
@pytest.mark.parametrize("empty", [{}, {"player": None}], ids=["players-left-out", "players-null"])
async def test_get_gac_brackets_reads_a_bracket_with_no_player_list_as_empty(
    run: Run, http_mock: HTTPMock, empty: dict[str, Any], limit: int
):
    def leaderboard(request: httpx.Request) -> httpx.Response:
        index = int(json.loads(request.content)["payload"]["groupId"].rsplit(":", 1)[1])
        return httpx.Response(200, json={"player": _players(index)} if index <= 1 else empty)

    http_mock.add_response(url=f"{URL}/getEvents", json={"gameEvent": [_GAC_EVENT]})
    http_mock.add_callback(leaderboard, url=LEADERBOARD_URL, is_reusable=True)

    assert await run("get_gac_brackets", league="kyber", limit=limit) == {0: _players(0), 1: _players(1)}


@pytest.mark.parametrize(
    ("last_bracket", "limit", "expected_brackets"),
    [
        pytest.param(-1, 0, [], id="bracket-0-empty"),
        pytest.param(0, 0, [0], id="one-bracket"),
        pytest.param(5, 0, [0, 1, 2, 3, 4, 5], id="several-brackets"),
        pytest.param(5, 3, [0, 1, 2], id="limit"),
        pytest.param(1, 3, [0, 1], id="limit-above-last-bracket"),
    ],
)
async def test_get_gac_brackets(
    run: Run, http_mock: HTTPMock, last_bracket: int, limit: int, expected_brackets: list[int]
):
    def leaderboard(request: httpx.Request) -> httpx.Response:
        index = int(json.loads(request.content)["payload"]["groupId"].rsplit(":", 1)[1])
        return httpx.Response(200, json={"player": _players(index) if index <= last_bracket else []})

    http_mock.add_response(url=f"{URL}/getEvents", json={"gameEvent": [_GAC_EVENT]})
    http_mock.add_callback(leaderboard, url=LEADERBOARD_URL, is_reusable=True)

    result = await run("get_gac_brackets", league="kyber", limit=limit)

    assert result == {index: _players(index) for index in expected_brackets}
    payloads = _payloads(http_mock, LEADERBOARD_URL)
    assert {(p["leaderboardType"], p["eventInstanceId"]) for p in payloads} == {(4, _EVENT_INSTANCE)}
    assert all(re.fullmatch(rf"{_EVENT_INSTANCE}:kyber:\d+", p["groupId"]) for p in payloads)


# ── _guild ───────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("identifier", "player_payload"),
    [
        pytest.param({"player_id": "pid_123"}, {"playerId": "pid_123"}, id="player-id"),
        pytest.param({"allycode": 123456789}, {"allyCode": "123456789"}, id="allycode"),
    ],
)
async def test_get_guild_members(
    run: Run, http_mock: HTTPMock, identifier: dict[str, Any], player_payload: dict[str, str]
):
    http_mock.add_response(url=f"{URL}/player", json={"guildId": "guild_abc"})
    http_mock.add_response(url=f"{URL}/guild", json={"member": [{"id": "m1"}, {"id": "m2"}]})

    assert await run("get_guild_members", **identifier) == [{"id": "m1"}, {"id": "m2"}]

    assert _payloads(http_mock, f"{URL}/player") == [player_payload]
    assert _payloads(http_mock, f"{URL}/guild") == [{"guildId": "guild_abc", "includeRecentGuildActivityInfo": True}]


# ── _game_data: get_localization_dictionary ──────────────────────────────


def _loc_bundle(*entries: tuple[str, str]) -> dict[str, str]:
    """A Comlink localization response: ``{"localizationBundle": <base64 zip of (filename, text) entries>}``."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, content in entries:
            zf.writestr(name, content)
    return {"localizationBundle": base64.b64encode(buf.getvalue()).decode("utf-8")}


_ENG_BUNDLE = _loc_bundle(("Loc_ENG_US.txt", "UNIT_A|Vader\n#comment line\nUNIT_B|Yoda\n"))


@pytest.mark.parametrize(
    ("kwargs", "bundle", "requested", "expected"),
    [
        pytest.param({}, _ENG_BUNDLE, "loc-v1:ENG_US", {"UNIT_A": "Vader", "UNIT_B": "Yoda"}, id="default-language"),
        pytest.param(
            {"language": "fre_fr"},
            _loc_bundle(("Loc_FRE_FR.txt", "UNIT_A|Vador\n")),
            "loc-v1:FRE_FR",
            {"UNIT_A": "Vador"},
            id="fre_fr",
        ),
    ],
)
async def test_get_localization_dictionary(
    run: Run,
    http_mock: HTTPMock,
    kwargs: dict[str, str],
    bundle: dict[str, str],
    requested: str,
    expected: dict[str, str],
):
    http_mock.add_response(url=f"{URL}/metadata", json=_METADATA)
    http_mock.add_response(url=f"{URL}/localization", json=bundle)

    assert await run("get_localization_dictionary", **kwargs) == expected
    # Only the one language is downloaded, at the version the metadata names.
    assert _payloads(http_mock, f"{URL}/localization") == [{"id": requested}]


# One parser reads the bundle for both implementations, so each way a bundle can be unreadable is a sync row. The
# async rows show that the parser's error reaches the caller of each async entry point.
@pytest.mark.parametrize(
    ("run", "kwargs", "bundle", "match"),
    [
        pytest.param("sync", {}, {"notTheBundle": "oops"}, "localizationBundle", id="sync-missing-bundle-key"),
        pytest.param("sync", {"language": "fre_fr"}, _ENG_BUNDLE, "Loc_FRE_FR.txt", id="sync-language-not-in-bundle"),
        pytest.param("async", {}, {"notTheBundle": "oops"}, "localizationBundle", id="async-missing-bundle-key"),
        pytest.param(
            "async-twin", {"language": "fre_fr"}, _ENG_BUNDLE, "Loc_FRE_FR.txt", id="async-twin-language-not-in-bundle"
        ),
    ],
    indirect=["run"],
)
async def test_get_localization_dictionary_bad_bundle_raises(
    run: Run, http_mock: HTTPMock, kwargs: dict[str, str], bundle: dict[str, str], match: str
):
    http_mock.add_response(url=f"{URL}/metadata", json=_METADATA)
    http_mock.add_response(url=f"{URL}/localization", json=bundle)

    with pytest.raises(SwgohComlinkValueError, match=match):
        await run("get_localization_dictionary", **kwargs)


# ── Argument and client validation (every client-backed helper) ──────────

# Minimal valid arguments for each helper, so the client check is the only thing that can fail.
_CLIENT_HELPERS: dict[str, dict[str, Any]] = {
    "get_current_gac_event": {},
    "get_gac_brackets": {"league": "kyber"},
    "get_guild_members": {"player_id": "pid"},
    "get_localization_dictionary": {},
}


def test_every_client_backed_helper_is_covered():
    discovered = {
        name
        for name in helpers.__all__
        if not name.startswith("async_")
        and inspect.isfunction(obj := getattr(helpers, name))
        and "comlink" in inspect.signature(obj).parameters
    }
    assert discovered == set(_CLIENT_HELPERS)


@pytest.mark.parametrize(
    ("name", "kwargs", "match"),
    [
        pytest.param("get_gac_brackets", {"league": None}, "league", id="gac-league-none"),
        pytest.param("get_gac_brackets", {"league": 123}, "league", id="gac-league-not-str"),
        pytest.param("get_guild_members", {"player_id": "pid", "allycode": 123456789}, "not both", id="guild-both-ids"),
        pytest.param("get_guild_members", {}, "required", id="guild-no-id"),
        *(
            pytest.param("get_localization_dictionary", {"language": language}, "non-empty string", id=f"loc-{label}")
            for label, language in [("empty", ""), ("none", None), ("int", 123)]
        ),
    ],
)
async def test_invalid_arguments_raise_before_any_request(
    run: Run, http_mock: HTTPMock, name: str, kwargs: dict[str, Any], match: str
):
    with pytest.raises(SwgohComlinkValueError, match=match):
        await run(name, **kwargs)

    assert http_mock.get_requests() == []


async def test_async_dispatch_defers_argument_errors_to_await():
    async with SwgohComlinkAsync(url=URL) as client:
        pending = helpers.get_guild_members(client)  # no error until awaited
        with pytest.raises(SwgohComlinkValueError, match="required"):
            await pending


def _bad_clients() -> list[Any]:
    rows = []
    for name, kwargs in _CLIENT_HELPERS.items():
        for helper in (name, f"async_{name}"):
            bad: list[tuple[str, Callable[[], Any]]] = [("none", lambda: None), ("object", object)]
            # The sync-named helper accepts both client kinds; only the async twin rejects a sync client.
            if helper != name:
                bad.append(("sync-client", lambda: SwgohComlink(url=URL)))
            rows += [pytest.param(helper, make, kwargs, id=f"{helper}-{label}") for label, make in bad]
    return rows


@pytest.mark.parametrize(("helper", "make_client", "kwargs"), _bad_clients())
async def test_invalid_client_is_rejected(helper: str, make_client: Callable[[], Any], kwargs: dict[str, Any]):
    client = make_client()
    with pytest.raises(SwgohComlinkValueError, match=rf"(?i)^{helper}\(\): .*comlink"):
        result = getattr(helpers, helper)(client, **kwargs)
        if inspect.isawaitable(result):
            await result
    if isinstance(client, SwgohComlink):
        client.close()


class _ExtendedComlink(SwgohComlink):
    __comlink_type__ = "ExtendedComlink"


class _ExtendedComlinkAsync(SwgohComlinkAsync):
    __comlink_type__ = "ExtendedComlinkAsync"


@pytest.mark.parametrize(
    ("client_class", "helper"),
    [
        pytest.param(_ExtendedComlink, "get_current_gac_event", id="sync-subclass"),
        pytest.param(_ExtendedComlinkAsync, "get_current_gac_event", id="async-subclass-dispatch"),
        pytest.param(_ExtendedComlinkAsync, "async_get_current_gac_event", id="async-subclass-twin"),
    ],
)
async def test_client_subclasses_are_accepted(http_mock: HTTPMock, client_class: type, helper: str):
    http_mock.add_response(json={"gameEvent": [_GAC_EVENT]})
    client = client_class(url=URL)

    result = getattr(helpers, helper)(client)
    assert (await result if inspect.isawaitable(result) else result) == _GAC_EVENT

    if isinstance(client, SwgohComlinkAsync):
        await client.aclose()
    else:
        client.close()
