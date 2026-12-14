"""Request-building tests run against both the sync and async Comlink clients.

The ``comlink``/``make_comlink`` fixtures (tests/unit/conftest.py) are parametrized over
:class:`SwgohComlink` and :class:`SwgohComlinkAsync`; tests drive them through the ``call``
fixture so one test body covers both implementations.
"""

from __future__ import annotations

import contextlib
import inspect
import json
import logging
import time
from collections.abc import Callable
from typing import Any, cast

import pytest

from swgoh_comlink import SwgohComlink, SwgohComlinkAsync, SwgohComlinkDeprecationWarning
from swgoh_comlink._base import SwgohComlinkBase
from swgoh_comlink._http import httpx
from swgoh_comlink.exceptions import SwgohComlinkException, SwgohComlinkValueError
from tests.http_mock import HTTPMock
from tests.unit.support import BASE_LOGGER, STATS_URL, URL, Call, Client, hmac_signature

# get_enums() first reads the game data version through /metadata, then fetches /enums.
ENUMS_URL = f"{URL}/enums"
METADATA_URL = f"{URL}/metadata"
METADATA = {"latestGamedataVersion": "game-v1", "latestLocalizationBundleVersion": "lang-v1"}


# ── Request shape ────────────────────────────────────────────────────────

REQUEST_CASES = [
    pytest.param(
        "get_player",
        {"allycode": 123456789},
        f"{URL}/player",
        {"payload": {"allyCode": "123456789"}, "enums": False},
        id="player-allycode",
    ),
    pytest.param(
        "get_player",
        {"player_id": "abc-123"},
        f"{URL}/player",
        {"payload": {"playerId": "abc-123"}, "enums": False},
        id="player-id",
    ),
    pytest.param(
        "get_game_data",
        {"version": "1.2.3", "include_pve_units": False, "request_segment": 4, "enums": True},
        f"{URL}/data",
        {
            "payload": {
                "version": "1.2.3",
                "devicePlatform": "Android",
                "includePveUnits": False,
                "requestSegment": 4,
            },
            "enums": True,
        },
        id="game-data",
    ),
    pytest.param(
        "get_guild",
        {"guild_id": "guild-1", "include_recent_guild_activity_info": True},
        f"{URL}/guild",
        {"payload": {"guildId": "guild-1", "includeRecentGuildActivityInfo": True}, "enums": False},
        id="guild",
    ),
    pytest.param(
        "get_guild",
        {"guild_id": "guild-1", "includeRecent": True},
        f"{URL}/guild",
        {"payload": {"guildId": "guild-1", "includeRecentGuildActivityInfo": True}, "enums": False},
        id="guild-alias",
    ),
    pytest.param(
        "get_events",
        {"enums": True},
        f"{URL}/getEvents",
        {"payload": {}, "enums": True},
        id="events",
    ),
    pytest.param(
        "get_localization",
        {"localization_id": "loc-v1"},
        f"{URL}/localization",
        {"unzip": False, "enums": False, "payload": {"id": "loc-v1"}},
        id="localization",
    ),
    pytest.param(
        "get_localization",
        {"localization_id": "loc-v1", "locale": "fra_fr"},
        f"{URL}/localization",
        {"unzip": False, "enums": False, "payload": {"id": "loc-v1:FRA_FR"}},
        id="localization-locale",
    ),
    pytest.param("get_game_metadata", {}, METADATA_URL, {}, id="metadata"),
    pytest.param("get_game_metadata", {"enums": True}, METADATA_URL, {"enums": True}, id="metadata-enums"),
    pytest.param(
        "get_game_metadata",
        {"client_specs": {"platform": "Android", "bundleId": "com.ea.game"}, "enums": True},
        METADATA_URL,
        {"payload": {"clientSpecs": {"platform": "Android", "bundleId": "com.ea.game"}}, "enums": True},
        id="metadata-client-specs",
    ),
    pytest.param(
        "get_player_arena",
        {"allycode": 123456789},
        f"{URL}/playerArena",
        {"payload": {"allyCode": "123456789", "playerDetailsOnly": False}, "enums": False},
        id="arena",
    ),
    pytest.param(
        "get_player_arena",
        {"allycode": 123456789, "player_details_only": True},
        f"{URL}/playerArena",
        {"payload": {"allyCode": "123456789", "playerDetailsOnly": True}, "enums": False},
        id="arena-details-only",
    ),
    pytest.param(
        "get_player_arena",
        {"allycode": 123456789, "playerDetailsOnly": True},
        f"{URL}/playerArena",
        {"payload": {"allyCode": "123456789", "playerDetailsOnly": True}, "enums": False},
        id="arena-alias-true",
    ),
    # Regression guard: param_alias once dropped a falsy camelCase alias value.
    pytest.param(
        "get_player_arena",
        {"allycode": 123456789, "playerDetailsOnly": False},
        f"{URL}/playerArena",
        {"payload": {"allyCode": "123456789", "playerDetailsOnly": False}, "enums": False},
        id="arena-alias-false",
    ),
    pytest.param(
        "get_guilds_by_name",
        {"name": "Test Guild", "start_index": 5, "count": 20},
        f"{URL}/getGuilds",
        {"payload": {"name": "Test Guild", "filterType": 4, "startIndex": 5, "count": 20}, "enums": False},
        id="guilds-by-name",
    ),
    pytest.param(
        "get_guilds_by_criteria",
        {"search_criteria": {"minMemberCount": 40}},
        f"{URL}/getGuilds",
        {
            "payload": {"searchCriteria": {"minMemberCount": 40}, "filterType": 5, "startIndex": 0, "count": 10},
            "enums": False,
        },
        id="guilds-by-criteria",
    ),
    pytest.param(
        "get_leaderboard",
        {"leaderboard_type": 4, "event_instance_id": "event1", "group_id": "group1"},
        f"{URL}/getLeaderboard",
        {"payload": {"leaderboardType": 4, "eventInstanceId": "event1", "groupId": "group1"}, "enums": False},
        id="leaderboard-type-4",
    ),
    pytest.param(
        "get_leaderboard",
        {"leaderboard_type": 6, "league": "kyber", "division": "1"},
        f"{URL}/getLeaderboard",
        {"payload": {"leaderboardType": 6, "league": 100, "division": 25}, "enums": False},
        id="leaderboard-type-6-str-division",
    ),
    pytest.param(
        "get_leaderboard",
        {"leaderboard_type": 6, "league": "carbonite", "division": 3},
        f"{URL}/getLeaderboard",
        {"payload": {"leaderboardType": 6, "league": 20, "division": 15}, "enums": False},
        id="leaderboard-type-6-int-division",
    ),
    pytest.param(
        "get_guild_leaderboard",
        {"leaderboard_id": [{"id": "lb1"}], "count": 50},
        f"{URL}/getGuildLeaderboard",
        {"payload": {"leaderboardId": [{"id": "lb1"}], "count": 50}, "enums": False},
        id="guild-leaderboard",
    ),
    pytest.param(
        "get_name_spaces",
        {"only_compatible": True},
        f"{URL}/getNameSpaces",
        {"payload": {"onlyCompatible": True}, "enums": False},
        id="name-spaces",
        # The deprecation itself is tested in test_health_endpoints.py.
        marks=pytest.mark.filterwarnings("ignore::swgoh_comlink.exceptions.SwgohComlinkDeprecationWarning"),
    ),
    pytest.param(
        "get_segmented_content",
        {"content_name_space": "test", "accept_language": "FRA_FR"},
        f"{URL}/getSegmentedContent",
        {"payload": {"contentNameSpace": "test", "acceptLanguage": "FRA_FR"}, "enums": False},
        id="segmented-content",
    ),
    # A dict payload is wrapped in a list before posting.
    pytest.param(
        "get_unit_stats",
        {"request_payload": {"unit": "data"}},
        f"{STATS_URL}/api",
        [{"unit": "data"}],
        id="unit-stats-dict",
    ),
    pytest.param(
        "get_unit_stats",
        {"request_payload": [{"unit": "data"}]},
        f"{STATS_URL}/api",
        [{"unit": "data"}],
        id="unit-stats-list",
    ),
    pytest.param(
        "get_unit_stats",
        {"request_payload": [{"unit": "data"}], "flags": ["calcGP", "gameStyle"], "language": "eng_us"},
        f"{STATS_URL}/api?flags=calcGP,gameStyle&language=eng_us",
        [{"unit": "data"}],
        id="unit-stats-flags",
    ),
]


@pytest.mark.parametrize(("method", "kwargs", "url", "body"), REQUEST_CASES)
async def test_request_shape(
    comlink: Client,
    call: Call,
    http_mock: HTTPMock,
    method: str,
    kwargs: dict[str, Any],
    url: str,
    body: Any,
) -> None:
    http_mock.add_response(json={"ok": 1})

    legacy = {"includeRecent", "playerDetailsOnly"} & kwargs.keys()
    with pytest.warns(SwgohComlinkDeprecationWarning) if legacy else contextlib.nullcontext():
        out = await call(comlink, method, **kwargs)

    request = http_mock.get_request()
    assert request is not None
    assert request.method == "POST"
    assert str(request.url) == url
    assert request.headers["Content-Type"] == "application/json"
    assert json.loads(request.content) == body
    assert out == {"ok": 1}


# ── Response handling ────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("response", "expected"),
    [
        pytest.param({"guild": {"profile": {"name": "Wrapped"}}}, {"profile": {"name": "Wrapped"}}, id="unwraps"),
        pytest.param({"profile": {"name": "Direct"}}, {"profile": {"name": "Direct"}}, id="no-guild-key"),
    ],
)
async def test_get_guild_unwraps_guild_key(
    comlink: Client, call: Call, http_mock: HTTPMock, response: dict[str, Any], expected: dict[str, Any]
) -> None:
    http_mock.add_response(json=response)

    assert await call(comlink, "get_guild", guild_id="guild-1") == expected


GAME_DATA_RESPONSE = {
    "units": [{"id": "U1"}],
    "skill": [],
    "category": {},
    "guildBanner": None,
    "requestSegment": 0,
    "version": "",
}


@pytest.mark.parametrize(
    ("kwargs", "expected"),
    [
        pytest.param({}, GAME_DATA_RESPONSE, id="default-keeps-everything"),
        pytest.param({"strip_empty": False}, GAME_DATA_RESPONSE, id="false-keeps-everything"),
        pytest.param(
            {"strip_empty": True},
            {"units": [{"id": "U1"}], "requestSegment": 0, "version": ""},
            id="true-drops-empty-and-null-collections-only",
        ),
    ],
)
async def test_get_game_data_strip_empty(
    comlink: Client, call: Call, http_mock: HTTPMock, kwargs: dict[str, Any], expected: dict[str, Any]
) -> None:
    http_mock.add_response(json=GAME_DATA_RESPONSE)

    assert await call(comlink, "get_game_data", version="v1", items="UNITS", **kwargs) == expected


async def test_get_game_data_strip_empty_is_keyword_only(comlink: Client) -> None:
    parameter = inspect.signature(comlink.get_game_data).parameters["strip_empty"]

    assert parameter.kind is inspect.Parameter.KEYWORD_ONLY
    assert parameter.default is False


@pytest.mark.parametrize(
    ("method", "metadata", "endpoint", "payload_key", "version"),
    [
        pytest.param(
            "get_game_data", {"latestGamedataVersion": "auto-1.0"}, "data", "version", "auto-1.0", id="game-data"
        ),
        pytest.param("get_localization", METADATA, "localization", "id", "lang-v1", id="localization"),
    ],
)
async def test_missing_version_is_read_from_metadata(
    comlink: Client,
    call: Call,
    http_mock: HTTPMock,
    method: str,
    metadata: dict[str, str],
    endpoint: str,
    payload_key: str,
    version: str,
) -> None:
    http_mock.add_response(url=METADATA_URL, json=metadata)
    http_mock.add_response(url=f"{URL}/{endpoint}", json={})

    await call(comlink, method)

    first, second = http_mock.get_requests()
    assert str(first.url) == METADATA_URL
    assert str(second.url) == f"{URL}/{endpoint}"
    assert json.loads(second.content)["payload"][payload_key] == version


async def test_get_enums_sends_get_without_body(comlink: Client, call: Call, http_mock: HTTPMock) -> None:
    http_mock.add_response(url=METADATA_URL, json=METADATA)
    http_mock.add_response(url=ENUMS_URL, json={"CombatType": {"1": "CHARACTER"}})

    out = await call(comlink, "get_enums")

    request = http_mock.get_request(url=ENUMS_URL)
    assert request is not None
    assert request.method == "GET"
    assert request.content == b""
    assert out == {"CombatType": {"1": "CHARACTER"}}


# What get_latest_game_data_version() returns is checked with the version cache, in test_version_cache.py.


# ── Errors ───────────────────────────────────────────────────────────────


async def test_request_error_raises_comlink_exception(comlink: Client, call: Call, http_mock: HTTPMock) -> None:
    http_mock.add_exception(httpx.ConnectError("Connection refused"), is_reusable=True)

    with pytest.raises(SwgohComlinkException):
        await call(comlink, "get_enums")


@pytest.mark.parametrize(
    ("method", "kwargs"),
    [
        pytest.param("get_player", {}, id="player-no-identifier"),
        pytest.param("get_game_data", {"version": "v1", "request_segment": 5}, id="game-data-segment-too-high"),
        pytest.param("get_game_data", {"version": "v1", "request_segment": -1}, id="game-data-segment-negative"),
        pytest.param("get_unit_stats", {"request_payload": [{}], "flags": ["invalidFlag"]}, id="unit-stats-bad-flag"),
        pytest.param("get_guild", {"guild_id": ""}, id="guild-empty-id"),
        pytest.param("get_leaderboard", {"leaderboard_type": 6, "league": "bad", "division": 1}, id="bad-league"),
        pytest.param("get_leaderboard", {"leaderboard_type": 6, "league": "kyber", "division": "9"}, id="bad-division"),
        pytest.param(
            "get_leaderboard", {"leaderboard_type": 6, "league": "kyber", "division": 0}, id="bad-int-division"
        ),
    ],
)
async def test_invalid_arguments_raise_before_any_request(
    comlink: Client, call: Call, http_mock: HTTPMock, method: str, kwargs: dict[str, Any]
) -> None:
    with pytest.raises(SwgohComlinkValueError):
        await call(comlink, method, **kwargs)

    assert http_mock.get_requests() == []


@pytest.mark.parametrize(
    ("kwargs", "valid_names"),
    [
        pytest.param({"league": "Bad", "division": 1}, "kyber, aurodium, chromium, bronzium, carbonite", id="league"),
        pytest.param({"league": "kyber", "division": "six"}, "1, 2, 3, 4, 5", id="division"),
    ],
)
async def test_unknown_leaderboard_name_lists_valid_names(
    comlink: Client, call: Call, http_mock: HTTPMock, kwargs: dict[str, Any], valid_names: str
) -> None:
    with pytest.raises(SwgohComlinkValueError, match=valid_names) as excinfo:
        await call(comlink, "get_leaderboard", leaderboard_type=6, **kwargs)

    assert not isinstance(excinfo.value, KeyError)
    assert http_mock.get_requests() == []


# ── Authentication ───────────────────────────────────────────────────────


def _comlink_signature(request: httpx.Request, secret_key: str) -> str:
    """Recompute an HMAC signature the way Comlink verifies it: from the request as it arrived.

    Comlink re-serializes the parsed JSON body compactly, and a bodiless request hashes ``""``.
    Deriving the expected value from the wire (not from the client's own inputs) catches any
    drift between the bytes that were signed and the bytes that were sent (see #51). The signed
    path is the one the request was sent to, query string included.
    """
    body = json.loads(request.content) if request.content else ""
    return hmac_signature(
        secret_key,
        request.headers["X-Date"],
        request.method,
        request.url.raw_path,
        json.dumps(body, separators=(",", ":")).encode(),
    )


@pytest.mark.parametrize(
    ("method", "kwargs"),
    [
        pytest.param("get_enums", {}, id="get-without-body"),
        pytest.param("get_player", {"allycode": 123456789}, id="post-with-body"),
        pytest.param("get_game_metadata", {}, id="post-with-empty-body"),
        pytest.param("get_livez", {}, id="health-probe-livez"),
        pytest.param("get_readyz", {}, id="health-probe-readyz"),
        # The stats request goes to /api?flags=calcGP,gameStyle&language=eng_us (the unit-stats-flags row of
        # REQUEST_CASES): the query string is part of what is signed.
        pytest.param(
            "get_unit_stats",
            {"request_payload": [{"unit": "data"}], "flags": ["calcGP", "gameStyle"], "language": "eng_us"},
            id="stats-path-with-a-query-string",
        ),
    ],
)
async def test_hmac_signature_matches_the_request_sent(
    make_comlink: Callable[..., Client], call: Call, http_mock: HTTPMock, method: str, kwargs: dict[str, Any]
) -> None:
    http_mock.add_response(json=METADATA, is_reusable=True)

    await call(make_comlink(access_key="pub", secret_key="priv"), method, **kwargs)

    requests = http_mock.get_requests()
    assert requests
    for request in requests:
        expected = f"HMAC-SHA256 Credential=pub,Signature={_comlink_signature(request, 'priv')}"
        assert request.headers["Authorization"] == expected, request.url


async def test_hmac_covers_exact_transmitted_bytes(
    make_comlink: Callable[..., Client], call: Call, http_mock: HTTPMock
) -> None:
    """Text outside ASCII is signed as the bytes that are sent, not as an escaped copy of them."""
    payload = {"name": "café 🚀", "nested": ["日本語", {}]}
    client = make_comlink(access_key="test-key", secret_key="test-secret")
    http_mock.add_response(json={})

    await call(client, "_post", endpoint="getGuilds", payload=payload)

    request = http_mock.get_request()
    assert request is not None
    signature = hmac_signature("test-secret", request.headers["X-Date"], "POST", b"/getGuilds", request.content)
    assert request.headers["Authorization"] == f"HMAC-SHA256 Credential=test-key,Signature={signature}"
    assert json.loads(request.content) == payload


def test_hmac_of_a_request_without_a_payload_hashes_the_empty_string(monkeypatch: pytest.MonkeyPatch) -> None:
    """A request without a payload is signed over ``""``, not ``{}``, as Comlink v4 verifies it (#51)."""
    monkeypatch.setattr(time, "time", lambda: 1700000000.0)
    client = SwgohComlink(access_key="mykey", secret_key="mysecret")

    headers = client._construct_request_headers("POST", "enums")

    client.close()
    signed = headers["Authorization"].split("Signature=")[1]
    assert signed == hmac_signature("mysecret", "1700000000000", "POST", b"/enums", b'""')
    # Before the fix the empty body was hashed as an empty object.
    assert signed != hmac_signature("mysecret", "1700000000000", "POST", b"/enums", b"{}")


# ── Client construction ──────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("kwargs", "verify_ssl"),
    [
        pytest.param({}, True, id="default"),
        pytest.param({"verify_ssl": True}, True, id="true"),
        pytest.param({"verify_ssl": False}, False, id="false"),
    ],
)
async def test_verify_ssl_reaches_both_http_clients(
    make_comlink: Callable[..., Client], monkeypatch: pytest.MonkeyPatch, kwargs: dict[str, bool], verify_ssl: bool
) -> None:
    seen: list[Any] = []

    def recording(constructor: Callable[..., Any]) -> Callable[..., Any]:
        def construct(*args: Any, **kwargs: Any) -> Any:
            seen.append(kwargs.get("verify"))
            return constructor(*args, **kwargs)

        return construct

    monkeypatch.setattr(httpx, "Client", recording(httpx.Client))
    monkeypatch.setattr(httpx, "AsyncClient", recording(httpx.AsyncClient))

    client = make_comlink(**kwargs)

    assert client.verify_ssl is verify_ssl
    # One HTTP client for Comlink, one for the stats service.
    assert seen == [verify_ssl, verify_ssl]


# ── Context managers ─────────────────────────────────────────────────────
# Kept per client: the ``with`` / ``async with`` statement is the behavior under test.


def test_sync_context_manager_closes_clients(http_mock: HTTPMock) -> None:
    http_mock.add_response(url=METADATA_URL, json=METADATA)
    http_mock.add_response(url=ENUMS_URL, json={"CombatType": 1})

    with SwgohComlink(url=URL) as client:
        assert client.get_enums() == {"CombatType": 1}

    assert client.client.is_closed
    assert client.stats_client.is_closed


async def test_async_context_manager_closes_clients(http_mock: HTTPMock) -> None:
    http_mock.add_response(url=METADATA_URL, json=METADATA)
    http_mock.add_response(url=ENUMS_URL, json={"CombatType": 1})

    async with SwgohComlinkAsync(url=URL) as client:
        assert await client.get_enums() == {"CombatType": 1}

    assert client.client.is_closed
    assert client.stats_client.is_closed


# ── Payloads that cannot be sent ─────────────────────────────────────────


@pytest.mark.parametrize("value", [float("nan"), float("inf")])
async def test_non_json_payload_raises_library_error(make_comlink, call, http_mock, value):
    client = make_comlink()
    with pytest.raises(SwgohComlinkValueError, match="cannot be sent as JSON"):
        await call(client, "_post", endpoint="getGuilds", payload={"value": value})
    assert http_mock.get_requests() == []


# ── Stats query string ───────────────────────────────────────────────────
#
# get_unit_stats() puts ``flags`` and ``language`` in the query string of the stats URL. The builder both
# clients share is checked directly; the unit-stats rows of REQUEST_CASES show each client sending what it builds.

build_stats_endpoint = SwgohComlinkBase._build_unit_stats_endpoint


@pytest.mark.parametrize(
    ("flags", "language", "expected"),
    [
        pytest.param(None, None, "api", id="neither"),
        pytest.param(["calcGP"], None, "api?flags=calcGP", id="flags-only"),
        pytest.param(None, "eng_us", "api?language=eng_us", id="language-only"),
        pytest.param(["calcGP", "onlyGP"], "eng_us", "api?flags=calcGP,onlyGP&language=eng_us", id="both"),
    ],
)
def test_stats_endpoint_for_valid_input(flags: list[str] | None, language: str | None, expected: str) -> None:
    assert build_stats_endpoint(flags=flags, language=language) == expected


@pytest.mark.parametrize(
    "flags",
    [pytest.param(["invalidFlag"], id="unknown-flag"), pytest.param("calcGP", id="not-a-list")],
)
def test_stats_flags_that_are_not_a_list_of_known_flags_raise(flags: Any) -> None:
    with pytest.raises(SwgohComlinkValueError, match="flags"):
        build_stats_endpoint(flags=flags)


# A language is checked before it reaches the URL, so it cannot add or change a query parameter.
@pytest.mark.parametrize(
    "language",
    [
        "eng_us&flags=onlyGP#x",
        "eng_us#x",
        "eng_us&x=1",
        "eng=us",
        "eng/us",
        "eng_us\n",
        " eng_us",
        "eng us",
        "english",
        "e_us",
        "engl_us",
        "eng_usa",
        "éng_us",
    ],
)
def test_stats_language_that_is_not_a_language_code_raises(language: str) -> None:
    with pytest.raises(SwgohComlinkValueError, match="language"):
        build_stats_endpoint(flags=["calcGP"], language=language)


def test_stats_language_that_is_not_a_string_raises() -> None:
    with pytest.raises(SwgohComlinkValueError, match="language"):
        build_stats_endpoint(language=cast(Any, 42))


@pytest.mark.parametrize("language", ["eng_us", "ENG_US", "Ger_De"])
def test_known_stats_language_is_accepted_without_a_warning(language: str, caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.WARNING, logger=BASE_LOGGER):
        assert build_stats_endpoint(language=language) == f"api?language={language}"

    assert [r for r in caplog.records if r.levelno >= logging.WARNING] == []


def test_unknown_well_formed_stats_language_warns_once_and_is_still_sent(caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.WARNING, logger=BASE_LOGGER):
        assert build_stats_endpoint(flags=["calcGP"], language="eng_uk") == "api?flags=calcGP&language=eng_uk"

    warnings = [r for r in caplog.records if r.levelno >= logging.WARNING]
    assert len(warnings) == 1
    assert "eng_uk" in warnings[0].getMessage()
    assert "eng_us" in warnings[0].getMessage()


async def test_client_rejects_a_stats_language_injection_before_sending(
    comlink: Client, call: Call, http_mock: HTTPMock
) -> None:
    with pytest.raises(SwgohComlinkValueError, match="language"):
        await call(comlink, "get_unit_stats", request_payload=[{"unit": "data"}], language="eng_us&flags=onlyGP#x")

    assert http_mock.get_requests() == []
