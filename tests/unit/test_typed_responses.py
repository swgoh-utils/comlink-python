"""Typed responses: ``wire`` TypedDicts describe the default dictionaries, and ``decode_as=`` decodes with msgspec."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Any, assert_type

import msgspec
import pytest

from swgoh_comlink import StatCalc, StatCalcAsync, SwgohComlink, SwgohComlinkAsync, models, wire
from swgoh_comlink.exceptions import SwgohComlinkClientError, SwgohComlinkDecodeError, SwgohComlinkTypeError
from swgoh_comlink.helpers import OmicronBreakdown, get_omicron_breakdown
from tests.http_mock import HTTPMock

RESOURCES = Path(__file__).resolve().parent.parent / "resources"

PLAYER: dict[str, Any] = {
    "name": "Test Player",
    "allyCode": "123456789",
    "level": 85,
    "rosterUnit": [
        {
            "definitionId": "BOSSK:SEVEN_STAR",
            "currentRarity": 7,
            "relic": {"currentTier": 9},
            "skill": [{"id": "leaderskill_BOSSK", "tier": 7}],
            "equippedStatMod": [{"id": "mod-1", "primaryStat": {"stat": {"unitStatId": 5, "statValueDecimal": "32"}}}],
        },
        {"definitionId": "HOUNDSTOOTH:SEVEN_STAR", "currentRarity": 7, "relic": None},
    ],
    "selectedPlayerTitle": None,
    "addedByALaterComlink": {"anything": 1},
}
GUILD: dict[str, Any] = {
    "profile": {"id": "guild-id", "name": "Test Guild", "memberCount": 2, "guildGalacticPower": "512000000"},
    "member": [{"playerId": "p1", "playerName": "One"}, {"playerId": "p2", "playerName": "Two"}],
}


class RosterEntry(msgspec.Struct, rename="camel"):
    definition_id: str


class Roster(msgspec.Struct, rename="camel"):
    """A caller's own type: only the fields it reads."""

    name: str
    roster_unit: list[RosterEntry]


# ── The default path ─────────────────────────────────────────────────────


async def test_default_path_still_returns_the_plain_dictionary(comlink, call, http_mock: HTTPMock) -> None:
    http_mock.add_response(json=PLAYER)
    player = await call(comlink, "get_player", allycode=123456789)
    assert type(player) is dict
    assert player == PLAYER


@pytest.mark.parametrize("body", [{"guild": GUILD}, GUILD], ids=["wrapped", "bare"])
async def test_default_path_still_unwraps_the_guild(comlink, call, http_mock: HTTPMock, body: dict[str, Any]) -> None:
    http_mock.add_response(json=body)
    assert await call(comlink, "get_guild", "guild-id") == GUILD


# ── decode_as ────────────────────────────────────────────────────────────


@pytest.mark.parametrize("caps", [{}, {"max_response_bytes": 100_000}], ids=["buffered", "capped"])
async def test_decode_as_generated_struct(make_comlink, call, http_mock: HTTPMock, caps: dict[str, int]) -> None:
    http_mock.add_response(json=PLAYER)
    player = await call(make_comlink(**caps), "get_player", allycode=123456789, decode_as=models.PlayerProfile)
    assert isinstance(player, models.PlayerProfile)
    assert (player.name, player.ally_code, player.level) == ("Test Player", "123456789", 85)
    bossk, hounds_tooth = player.roster_unit
    assert bossk.definition_id == "BOSSK:SEVEN_STAR"
    assert bossk.relic is not None and bossk.relic.current_tier == 9
    assert bossk.equipped_stat_mod[0].primary_stat is not None
    assert bossk.equipped_stat_mod[0].primary_stat.stat == models.Stat(unit_stat_id=5, stat_value_decimal="32")
    # null for an unset message, and a default for a key the response left out
    assert hounds_tooth.relic is None and player.selected_player_title is None
    assert player.guild_name == "" and player.datacron == []
    # a key the Struct does not declare is dropped, not an error
    assert not hasattr(player, "added_by_a_later_comlink")


async def test_decode_as_a_callers_own_type_builds_only_its_fields(comlink, call, http_mock: HTTPMock) -> None:
    http_mock.add_response(json=PLAYER)
    roster = await call(comlink, "get_player", allycode=123456789, decode_as=Roster)
    assert roster == Roster(
        name="Test Player",
        roster_unit=[RosterEntry("BOSSK:SEVEN_STAR"), RosterEntry("HOUNDSTOOTH:SEVEN_STAR")],
    )


@pytest.mark.parametrize("body", [{"guild": GUILD}, GUILD, {"guild": None, **GUILD}], ids=["wrapped", "bare", "null"])
async def test_decode_as_unwraps_the_guild(comlink, call, http_mock: HTTPMock, body: dict[str, Any]) -> None:
    http_mock.add_response(json=body)
    guild = await call(comlink, "get_guild", "guild-id", decode_as=models.Guild)
    assert isinstance(guild, models.Guild)
    assert guild.profile is not None
    assert (guild.profile.name, guild.profile.guild_galactic_power) == ("Test Guild", "512000000")
    assert [member.player_name for member in guild.member] == ["One", "Two"]


async def test_decode_as_sends_the_same_request(comlink, call, http_mock: HTTPMock) -> None:
    http_mock.add_response(json=PLAYER, is_reusable=True)
    await call(comlink, "get_player", allycode=123456789)
    await call(comlink, "get_player", allycode=123456789, decode_as=Roster)
    plain, typed = http_mock.get_requests()
    assert (plain.method, plain.url, plain.content) == (typed.method, typed.url, typed.content)


# ── decode_as failures ───────────────────────────────────────────────────


async def test_a_response_that_does_not_match_raises_the_decode_error(comlink, call, http_mock: HTTPMock) -> None:
    """An ``enums=True`` response carries names where the generated Structs declare integers."""
    body = json.loads(json.dumps(PLAYER))
    body["rosterUnit"][0]["currentRarity"] = "SEVEN_STAR"
    http_mock.add_response(json=body)
    with pytest.raises(SwgohComlinkDecodeError, match=r"PlayerProfile.*\$\.rosterUnit\[0\]\.currentRarity") as caught:
        await call(comlink, "get_player", allycode=123456789, enums=True, decode_as=models.PlayerProfile)
    assert isinstance(caught.value.__cause__, msgspec.ValidationError)
    assert isinstance(caught.value, ValueError)
    assert "SEVEN_STAR" not in str(caught.value)  # the body is not echoed


async def test_a_typed_dict_target_is_validated(comlink, call, http_mock: HTTPMock) -> None:
    http_mock.add_response(json=PLAYER)
    with pytest.raises(SwgohComlinkDecodeError, match="missing required field"):
        await call(comlink, "get_player", allycode=123456789, decode_as=wire.PlayerProfile)


async def test_malformed_json_raises_the_decode_error(comlink, call, http_mock: HTTPMock) -> None:
    http_mock.add_response(content=b"<html>error</html>")
    with pytest.raises(SwgohComlinkDecodeError) as caught:
        await call(comlink, "get_player", allycode=123456789, decode_as=Roster)
    assert isinstance(caught.value.__cause__, msgspec.DecodeError)
    assert "html" not in str(caught.value)


async def test_an_http_error_is_raised_before_decoding(comlink, call, http_mock: HTTPMock) -> None:
    http_mock.add_response(status_code=400, json={"code": 400, "message": "bad request"})
    with pytest.raises(SwgohComlinkClientError):
        await call(comlink, "get_player", allycode=123456789, decode_as=Roster)


async def test_an_undecodable_target_is_refused_before_a_request(comlink, call, http_mock: HTTPMock) -> None:
    with pytest.raises(SwgohComlinkTypeError, match="decode_as=5 is not a type"):
        await call(comlink, "get_player", allycode=123456789, decode_as=5)
    assert http_mock.get_requests() == []


async def test_a_class_name_given_as_a_string_says_to_pass_the_class(comlink, call, http_mock: HTTPMock) -> None:
    with pytest.raises(SwgohComlinkTypeError, match="is a string. Pass the class itself, not its name"):
        await call(comlink, "get_player", allycode=123456789, decode_as="swgoh_comlink.models.PlayerProfile")
    assert http_mock.get_requests() == []


async def test_missing_msgspec_is_reported_before_a_request(
    comlink, call, http_mock: HTTPMock, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setitem(sys.modules, "msgspec", None)  # makes `import msgspec` raise ImportError
    with pytest.raises(ImportError, match=r"swgoh_comlink\[msgspec\]"):
        await call(comlink, "get_player", allycode=123456789, decode_as=Roster)
    assert http_mock.get_requests() == []


async def test_the_default_path_does_not_need_msgspec(
    comlink, call, http_mock: HTTPMock, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setitem(sys.modules, "msgspec", None)
    http_mock.add_response(json={"guild": GUILD})
    assert await call(comlink, "get_guild", "guild-id") == GUILD


# ── The generated modules ────────────────────────────────────────────────


def test_every_struct_encodes_to_its_typed_dict_keys() -> None:
    """``wire`` and ``models`` are two renderings of one schema: same classes, same wire keys."""
    assert models.__all__ == wire.__all__
    for name in models.__all__:
        encoded = {field.encode_name for field in msgspec.structs.fields(getattr(models, name))}
        assert encoded == set(getattr(wire, name).__annotations__), name


def _preserved(sent: Any, decoded: Any) -> bool:
    """Whether every non-null value in *sent* is in *decoded* unchanged."""
    if isinstance(sent, dict):
        return all(k in decoded and _preserved(v, decoded[k]) for k, v in sent.items() if v is not None)
    if isinstance(sent, list):
        return len(sent) == len(decoded) and all(map(_preserved, sent, decoded))
    return sent == decoded


def test_generated_struct_loses_nothing_from_a_recorded_player() -> None:
    body = (RESOURCES / "example-player.json").read_bytes()
    player = msgspec.json.decode(body, type=models.PlayerProfile)
    assert len(player.roster_unit) == 386
    assert _preserved(json.loads(body), msgspec.to_builtins(player))


# ── What type checkers see (checked by ty; never run) ────────────────────

if TYPE_CHECKING:

    async def _typecheck_return_types(sync: SwgohComlink, aio: SwgohComlinkAsync, flag: bool) -> None:
        player = sync.get_player(allycode=1)
        assert_type(player, wire.PlayerProfile)
        assert_type(player["rosterUnit"][0]["definitionId"], str)
        assert_type(player["rosterUnit"][0]["relic"], wire.Relic | None)
        assert_type(await aio.get_player(allycode=1), wire.PlayerProfile)
        assert_type(await aio.get_guild("g"), wire.Guild)

        # enums=True sends names for enum values, which the TypedDicts do not describe
        assert_type(sync.get_player(allycode=1, enums=True), dict[str, Any])
        assert_type(sync.get_guild("g", enums=flag), dict[str, Any])

        # decode_as returns the type it was given
        assert_type(sync.get_player(allycode=1, decode_as=models.PlayerProfile), models.PlayerProfile)
        assert_type(await aio.get_player(allycode=1, decode_as=Roster), Roster)
        assert_type(await aio.get_guild("g", decode_as=models.Guild), models.Guild)
        assert_type(sync.get_player(allycode=1, decode_as=models.PlayerProfile).roster_unit[0].current_rarity, int)

    async def _typecheck_typed_players_feed_the_library(
        sync: SwgohComlink, calc: StatCalc, acalc: StatCalcAsync, game: dict[str, Any]
    ) -> None:
        """What ``get_player()`` returns is accepted by the calculator and the helpers without a cast."""
        player = sync.get_player(allycode=1)
        # `stats` and `gp` are the calculator's additions, so its result is a plain dictionary
        assert_type(calc.calc_player_stats(player), dict[str, Any])
        assert_type(calc.calc_player_stats([player, player]), list[dict[str, Any]])
        assert_type(await acalc.acalc_player_stats(player, datacron_id="d"), dict[str, Any])
        assert_type(await acalc.acalc_player_stats([player]), list[dict[str, Any]])
        assert_type(get_omicron_breakdown([player], game["skill"], game["units"]), OmicronBreakdown)
