"""Typed responses: ``wire`` TypedDicts describe the default dictionaries, and ``decode_as=`` decodes with msgspec."""

from __future__ import annotations

import dataclasses
import inspect
import json
import subprocess
import sys
import typing
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import TYPE_CHECKING, Any, TypedDict, assert_type

import msgspec
import pytest

from swgoh_comlink import StatCalc, StatCalcAsync, SwgohComlink, SwgohComlinkAsync, models, wire
from swgoh_comlink.exceptions import (
    SwgohComlinkClientError,
    SwgohComlinkDecodeError,
    SwgohComlinkTypeError,
    SwgohComlinkValueError,
)
from swgoh_comlink.helpers import (
    GuildActivity,
    OmicronBreakdown,
    get_current_datacron_sets,
    get_event_schedule,
    get_game_config,
    get_guild_activity,
    get_omicron_breakdown,
    get_playable_units,
    get_raid_leaderboard_ids,
    get_unit_abilities,
)
from tests.http_mock import HTTPMock

Client = SwgohComlink | SwgohComlinkAsync
Call = Callable[..., Awaitable[Any]]
MakeComlink = Callable[..., Client]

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


async def test_default_path_still_returns_the_plain_dictionary(
    comlink: Client, call: Call, http_mock: HTTPMock
) -> None:
    http_mock.add_response(json=PLAYER)
    player = await call(comlink, "get_player", allycode=123456789)
    assert type(player) is dict
    assert player == PLAYER


@pytest.mark.parametrize("body", [{"guild": GUILD}, GUILD], ids=["wrapped", "bare"])
async def test_default_path_still_unwraps_the_guild(
    comlink: Client, call: Call, http_mock: HTTPMock, body: dict[str, Any]
) -> None:
    http_mock.add_response(json=body)
    assert await call(comlink, "get_guild", "guild-id") == GUILD


# ── decode_as ────────────────────────────────────────────────────────────


@pytest.mark.parametrize("caps", [{}, {"max_response_bytes": 100_000}], ids=["buffered", "capped"])
async def test_decode_as_generated_struct(
    make_comlink: MakeComlink, call: Call, http_mock: HTTPMock, caps: dict[str, int]
) -> None:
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


async def test_decode_as_a_callers_own_type_builds_only_its_fields(
    comlink: Client, call: Call, http_mock: HTTPMock
) -> None:
    http_mock.add_response(json=PLAYER)
    roster = await call(comlink, "get_player", allycode=123456789, decode_as=Roster)
    assert roster == Roster(
        name="Test Player",
        roster_unit=[RosterEntry("BOSSK:SEVEN_STAR"), RosterEntry("HOUNDSTOOTH:SEVEN_STAR")],
    )


@pytest.mark.parametrize("body", [{"guild": GUILD}, GUILD], ids=["wrapped", "bare"])
async def test_decode_as_unwraps_the_guild(
    comlink: Client, call: Call, http_mock: HTTPMock, body: dict[str, Any]
) -> None:
    http_mock.add_response(json=body)
    guild = await call(comlink, "get_guild", "guild-id", decode_as=models.Guild)
    assert isinstance(guild, models.Guild)
    assert guild.profile is not None
    assert (guild.profile.name, guild.profile.guild_galactic_power) == ("Test Guild", "512000000")
    assert [member.player_name for member in guild.member] == ["One", "Two"]


class GuildResponse(msgspec.Struct):
    """A caller's own type for the whole ``{"guild": ...}`` response, with a default as a response type might have."""

    guild: dict[str, Any] | None = None


@dataclasses.dataclass
class GuildResponseDataclass:
    guild: dict[str, Any]


class GuildResponseDict(TypedDict):
    guild: dict[str, Any]


@pytest.mark.parametrize(
    ("target", "read"),
    [
        pytest.param(GuildResponse, lambda response: response.guild, id="struct"),
        pytest.param(GuildResponseDataclass, lambda response: response.guild, id="dataclass"),
        pytest.param(GuildResponseDict, lambda response: response["guild"], id="typed-dict"),
    ],
)
async def test_decode_as_a_type_that_declares_the_guild_key_gets_the_whole_response(
    comlink: Client, call: Call, http_mock: HTTPMock, target: type[Any], read: Callable[[Any], Any]
) -> None:
    """Such a type describes the wrapper, so the guild is not unwrapped out from under it."""
    http_mock.add_response(json={"guild": GUILD})
    response = await call(comlink, "get_guild", "guild-id", decode_as=target)
    assert read(response) == GUILD


async def test_decode_as_a_null_guild_is_a_decode_error(comlink: Client, call: Call, http_mock: HTTPMock) -> None:
    """The dictionary path returns ``None`` here. A model cannot, so an empty ``Guild`` must not stand in for it."""
    http_mock.add_response(json={"guild": None})
    with pytest.raises(SwgohComlinkDecodeError, match=r"Guild: Expected `object`, got `null` - at `\$\.guild`"):
        await call(comlink, "get_guild", "guild-id", decode_as=models.Guild)


async def test_decode_as_sends_the_same_request(comlink: Client, call: Call, http_mock: HTTPMock) -> None:
    http_mock.add_response(json=PLAYER, is_reusable=True)
    await call(comlink, "get_player", allycode=123456789)
    await call(comlink, "get_player", allycode=123456789, decode_as=Roster)
    plain, typed = http_mock.get_requests()
    assert (plain.method, plain.url, plain.content) == (typed.method, typed.url, typed.content)


# ── decode_as failures ───────────────────────────────────────────────────


async def test_a_response_that_does_not_match_raises_the_decode_error(
    comlink: Client, call: Call, http_mock: HTTPMock
) -> None:
    """An ``enums=True`` response carries names where the generated Structs declare integers."""
    body = json.loads(json.dumps(PLAYER))
    body["rosterUnit"][0]["currentRarity"] = "SEVEN_STAR"
    http_mock.add_response(json=body)
    with pytest.raises(SwgohComlinkDecodeError, match=r"PlayerProfile.*\$\.rosterUnit\[0\]\.currentRarity") as caught:
        await call(comlink, "get_player", allycode=123456789, enums=True, decode_as=models.PlayerProfile)
    assert isinstance(caught.value.__cause__, msgspec.ValidationError)
    assert isinstance(caught.value, ValueError)
    assert "SEVEN_STAR" not in str(caught.value)  # the body is not echoed


ERROR_BODY = {"code": 5, "message": "player not found", "details": []}


@pytest.mark.parametrize(
    ("method", "args", "model", "body"),
    [
        pytest.param("get_player", {"allycode": 123456789}, models.PlayerProfile, ERROR_BODY, id="error-shaped-body"),
        pytest.param("get_player", {"allycode": 123456789}, models.Guild, PLAYER, id="another-methods-class"),
        pytest.param("get_guild", {"guild_id": "guild-id"}, models.Guild, {"guild": ERROR_BODY}, id="wrapped"),
        pytest.param("get_guild", {"guild_id": "guild-id"}, models.Guild, ERROR_BODY, id="bare"),
    ],
)
async def test_a_generated_model_refuses_an_object_with_none_of_its_keys(
    comlink: Client,
    call: Call,
    http_mock: HTTPMock,
    method: str,
    args: dict[str, Any],
    model: type[Any],
    body: dict[str, Any],
) -> None:
    """Every generated attribute has a default, so without this any JSON object would decode to an empty model."""
    http_mock.add_response(json=body)
    with pytest.raises(SwgohComlinkDecodeError, match=f"has none of the keys {model.__name__} declares") as caught:
        await call(comlink, method, **args, decode_as=model)
    assert isinstance(caught.value.__cause__, msgspec.ValidationError)
    assert "player not found" not in str(caught.value)  # the body is not echoed


@pytest.mark.parametrize(
    ("method", "args", "model", "body"),
    [
        pytest.param("get_player", {"allycode": 123456789}, models.PlayerProfile, {}, id="empty-object"),
        pytest.param("get_guild", {"guild_id": "guild-id"}, models.Guild, {"guild": {}}, id="empty-guild"),
        pytest.param("get_guilds_by_name", {"name": "none"}, models.GuildSearchResults, {"guild": []}, id="no-matches"),
        pytest.param("get_player", {"allycode": 123456789}, models.PlayerProfile, {"name": ""}, id="default-value"),
    ],
)
async def test_a_generated_model_still_decodes_a_response_that_holds_nothing(
    comlink: Client,
    call: Call,
    http_mock: HTTPMock,
    method: str,
    args: dict[str, Any],
    model: type[Any],
    body: dict[str, Any],
) -> None:
    """Only keys the model does not know are refused. No keys, or its own keys with empty values, is a real answer."""
    http_mock.add_response(json=body)
    assert await call(comlink, method, **args, decode_as=model) == model()


class OnlyOptional(msgspec.Struct):
    units: list[int] = []


async def test_a_callers_own_type_is_not_checked_for_unrelated_keys(
    comlink: Client, call: Call, http_mock: HTTPMock
) -> None:
    """A caller says what a type of theirs requires by leaving the default off a field."""
    http_mock.add_response(json=ERROR_BODY)
    assert await call(comlink, "get_player", allycode=123456789, decode_as=OnlyOptional) == OnlyOptional()


async def test_a_typed_dict_target_is_validated(comlink: Client, call: Call, http_mock: HTTPMock) -> None:
    http_mock.add_response(json=PLAYER)
    with pytest.raises(SwgohComlinkDecodeError, match="missing required field"):
        await call(comlink, "get_player", allycode=123456789, decode_as=wire.PlayerProfile)


async def test_malformed_json_raises_the_decode_error(comlink: Client, call: Call, http_mock: HTTPMock) -> None:
    http_mock.add_response(content=b"<html>error</html>")
    with pytest.raises(SwgohComlinkDecodeError) as caught:
        await call(comlink, "get_player", allycode=123456789, decode_as=Roster)
    assert isinstance(caught.value.__cause__, msgspec.DecodeError)
    assert "html" not in str(caught.value)


async def test_an_http_error_is_raised_before_decoding(comlink: Client, call: Call, http_mock: HTTPMock) -> None:
    http_mock.add_response(status_code=400, json={"code": 400, "message": "bad request"})
    with pytest.raises(SwgohComlinkClientError):
        await call(comlink, "get_player", allycode=123456789, decode_as=Roster)


async def test_an_undecodable_target_is_refused_before_a_request(
    comlink: Client, call: Call, http_mock: HTTPMock
) -> None:
    with pytest.raises(SwgohComlinkTypeError, match="decode_as=5 is not a type"):
        await call(comlink, "get_player", allycode=123456789, decode_as=5)
    assert http_mock.get_requests() == []


async def test_a_type_naming_something_undefined_is_refused_before_a_request(
    comlink: Client, call: Call, http_mock: HTTPMock
) -> None:
    # A field whose annotation is the name of a class that does not exist.
    broken = msgspec.defstruct("Broken", [("unit", "NoSuchType")])
    with pytest.raises(
        SwgohComlinkTypeError, match="decode_as=Broken is not a type .*name 'NoSuchType' is not defined"
    ):
        await call(comlink, "get_player", allycode=123456789, decode_as=broken)
    assert http_mock.get_requests() == []


@pytest.mark.parametrize(
    ("target", "shown"),
    [
        (Roster, "Roster"),
        (dict[str, int], "dict[str, int]"),
        (list[Roster], "list[test_typed_responses.Roster]"),
        (Roster | None, "test_typed_responses.Roster | None"),
    ],
    ids=["class", "dict", "list", "optional"],
)
async def test_a_decode_error_names_the_type_in_full(
    comlink: Client, call: Call, http_mock: HTTPMock, target: Any, shown: str
) -> None:
    http_mock.add_response(json="not an object")
    with pytest.raises(SwgohComlinkDecodeError) as caught:
        await call(comlink, "get_player", allycode=123456789, decode_as=target)
    assert f"could not be decoded as {shown}: " in str(caught.value).replace("tests.unit.", "")


async def test_a_class_name_given_as_a_string_says_to_pass_the_class(
    comlink: Client, call: Call, http_mock: HTTPMock
) -> None:
    with pytest.raises(SwgohComlinkTypeError, match="is a string. Pass the class itself, not its name"):
        await call(comlink, "get_player", allycode=123456789, decode_as="swgoh_comlink.models.PlayerProfile")
    assert http_mock.get_requests() == []


async def test_missing_msgspec_is_reported_before_a_request(
    comlink: Client, call: Call, http_mock: HTTPMock, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setitem(sys.modules, "msgspec", None)  # makes `import msgspec` raise ImportError
    with pytest.raises(ImportError, match=r"swgoh_comlink\[msgspec\]"):
        await call(comlink, "get_player", allycode=123456789, decode_as=Roster)
    assert http_mock.get_requests() == []


async def test_the_default_path_does_not_need_msgspec(
    comlink: Client, call: Call, http_mock: HTTPMock, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setitem(sys.modules, "msgspec", None)
    http_mock.add_response(json={"guild": GUILD})
    assert await call(comlink, "get_guild", "guild-id") == GUILD


# ── decode_as on the other get_ methods ──────────────────────────────────


class StatUnit(msgspec.Struct, rename="camel"):
    definition_id: str


GUILD_PROFILE = {"id": "guild-id", "name": "Test Guild", "memberCount": 2}

# Each method that returns a response body: its arguments, a body the service could send, and a type to decode
# it into. The arguments are chosen so the call makes exactly one request.
DECODABLE = [
    pytest.param(
        "get_player_arena",
        {"allycode": 123456789},
        {"name": "Test Player", "allyCode": "123456789", "pvpProfile": [{"tab": 1, "rank": 5}]},
        models.PlayerArenaProfile,
        id="get_player_arena",
    ),
    pytest.param(
        "get_guilds_by_name",
        {"name": "Test"},
        {"guild": [GUILD_PROFILE], "totalRecords": 1},
        models.GuildSearchResults,
        id="get_guilds_by_name",
    ),
    pytest.param(
        "get_guilds_by_criteria",
        {"search_criteria": {"minMemberCount": 1}},
        {"guild": [GUILD_PROFILE], "totalRecords": 1},
        models.GuildSearchResults,
        id="get_guilds_by_criteria",
    ),
    pytest.param(
        "get_leaderboard",
        {"leaderboard_type": 4, "event_instance_id": "event:instance", "group_id": "group"},
        {"player": [{"id": "p1", "name": "One", "power": 900}]},
        models.LeaderboardResponse,
        id="get_leaderboard",
    ),
    pytest.param(
        "get_guild_leaderboard",
        {"leaderboard_id": [{"leaderboardType": 0, "monthOffset": 0}]},
        {"leaderboard": [{"resetTimestamp": "1700000000"}]},
        models.GuildLeaderboardResponse,
        id="get_guild_leaderboard",
    ),
    pytest.param(
        "get_events",
        {},
        {"gameEvent": [{"descKey": "EVENT_DESC", "combatType": 1}]},
        models.Events,
        id="get_events",
    ),
    pytest.param(
        "get_game_metadata",
        {},
        {"latestGamedataVersion": "0.37.1:abc", "latestLocalizationBundleVersion": "loc-1", "assetVersion": 4012},
        models.GameMetadata,
        id="get_game_metadata",
    ),
    pytest.param(
        "get_game_data",
        {"version": "0.37.1:abc"},
        {"skill": [{"id": "skill-1", "nameKey": "SKILL_NAME", "isZeta": True}], "units": []},
        models.GameData,
        id="get_game_data",
    ),
    pytest.param(
        "get_segmented_content",
        {},
        {"content": {"segments": []}},
        models.SegmentedContentResponse,
        id="get_segmented_content",
    ),
    # The three below have no generated model: the caller names the shape.
    pytest.param(
        "get_localization",
        {"localization_id": "loc-1", "unzip": True},
        {"Loc_ENG_US.txt": "KEY|Text", "Loc_Key_Mapping.txt": "1|KEY"},
        dict[str, str],
        id="get_localization",
    ),
    pytest.param(
        "get_enums", {}, {"Rarity": {"ONE_STAR": 1, "SEVEN_STAR": 7}}, dict[str, dict[str, int]], id="get_enums"
    ),
    pytest.param(
        "get_unit_stats",
        {"request_payload": [{"definitionId": "BOSSK:SEVEN_STAR"}]},
        [{"definitionId": "BOSSK:SEVEN_STAR"}],
        list[StatUnit],
        id="get_unit_stats",
    ),
]


@pytest.mark.parametrize(("method", "arguments", "body", "target"), DECODABLE)
async def test_decode_as_on_every_get_method(
    comlink: Client, call: Call, http_mock: HTTPMock, method: str, arguments: dict[str, Any], body: Any, target: Any
) -> None:
    http_mock.add_response(json=body)
    result = await call(comlink, method, **arguments, decode_as=target)
    if isinstance(target, type):
        assert type(result) is target
    assert _preserved(body, msgspec.to_builtins(result))
    assert len(http_mock.get_requests()) == 1


@pytest.mark.parametrize(("method", "arguments", "body", "target"), DECODABLE)
async def test_decode_as_sends_the_same_request_on_every_get_method(
    comlink: Client, call: Call, http_mock: HTTPMock, method: str, arguments: dict[str, Any], body: Any, target: Any
) -> None:
    http_mock.add_response(json=body, is_reusable=True)
    await call(comlink, method, **arguments)
    sent_plain = http_mock.get_requests()
    await call(comlink, method, **arguments, decode_as=target)
    sent = http_mock.get_requests()
    # The typed call sent one request of its own, so the two compared below are not the same request.
    assert len(sent) == len(sent_plain) + 1
    plain, typed = sent_plain[-1], sent[-1]
    assert (plain.method, plain.url, plain.content) == (typed.method, typed.url, typed.content)


@pytest.mark.parametrize(("method", "arguments", "body", "target"), DECODABLE)
async def test_missing_msgspec_is_reported_before_a_request_on_every_get_method(
    comlink: Client,
    call: Call,
    http_mock: HTTPMock,
    monkeypatch: pytest.MonkeyPatch,
    method: str,
    arguments: dict[str, Any],
    body: Any,
    target: Any,
) -> None:
    monkeypatch.setitem(sys.modules, "msgspec", None)
    with pytest.raises(ImportError, match=r"swgoh_comlink\[msgspec\]"):
        await call(comlink, method, **arguments, decode_as=target)
    assert http_mock.get_requests() == []


async def test_game_data_refuses_strip_empty_with_decode_as(comlink: Client, call: Call, http_mock: HTTPMock) -> None:
    with pytest.raises(SwgohComlinkValueError, match="strip_empty .* cannot be combined with decode_as"):
        await call(comlink, "get_game_data", version="0.37.1:abc", strip_empty=True, decode_as=models.GameData)
    assert http_mock.get_requests() == []


async def test_decoded_metadata_does_not_refresh_the_version_cache(
    comlink: Client, call: Call, http_mock: HTTPMock
) -> None:
    body = {"latestGamedataVersion": "0.37.1:abc", "latestLocalizationBundleVersion": "loc-1"}
    http_mock.add_response(json=body, is_reusable=True)
    metadata = await call(comlink, "get_game_metadata", decode_as=models.GameMetadata)
    assert metadata.latest_gamedata_version == "0.37.1:abc"
    # The versions were not cached from the decoded response, so asking for them fetches the metadata again.
    assert await call(comlink, "get_latest_game_data_version") == {"game": "0.37.1:abc", "language": "loc-1"}
    assert len(http_mock.get_requests()) == 2


async def test_decoded_enums_are_fetched_every_time_and_not_cached(
    comlink: Client, call: Call, http_mock: HTTPMock
) -> None:
    http_mock.add_response(json={"Rarity": {"SEVEN_STAR": 7}}, is_reusable=True)
    for _ in range(2):
        assert await call(comlink, "get_enums", decode_as=dict[str, dict[str, int]]) == {"Rarity": {"SEVEN_STAR": 7}}
    requests = http_mock.get_requests()
    assert [request.url.path for request in requests] == ["/enums", "/enums"]
    assert comlink.enums_cache.enums is None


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


# ── Annotations at runtime ───────────────────────────────────────────────


@pytest.mark.parametrize(
    "function",
    [
        StatCalc.calc_char_stats,
        StatCalc.calc_ship_stats,
        StatCalc.calc_char_gp,
        StatCalc.calc_ship_gp,
        StatCalc.calc_player_stats,
        StatCalcAsync.acalc_char_stats,
        StatCalcAsync.acalc_ship_stats,
        StatCalcAsync.acalc_player_stats,
        get_omicron_breakdown,
        get_guild_activity,
        SwgohComlink.get_player,
        SwgohComlinkAsync.get_guild,
    ],
    ids=lambda function: function.__qualname__,
)
def test_annotations_that_name_a_wire_type_can_be_evaluated(function: Callable[..., Any]) -> None:
    """``wire`` is not imported with the package, so a signature that named it directly would raise NameError."""
    assert "return" in typing.get_type_hints(function)


def test_importing_the_package_does_not_import_the_generated_modules() -> None:
    script = (
        "import sys, swgoh_comlink, swgoh_comlink.helpers, swgoh_comlink.StatCalc\n"
        "loaded = sorted({'swgoh_comlink.wire', 'swgoh_comlink.models', 'msgspec'} & set(sys.modules))\n"
        "assert not loaded, loaded\n"
    )
    subprocess.run([sys.executable, "-c", script], check=True)


# ── The typed dictionary each method returns by default ──────────────────

# The class of each method in the table of docs/typed-responses.md, and of the older names of those methods.
WIRE_RETURNS = {
    "get_player": "PlayerProfile",
    "get_player_arena": "PlayerArenaProfile",
    "get_arena": "PlayerArenaProfile",
    "get_player_arena_profile": "PlayerArenaProfile",
    "get_guild": "Guild",
    "get_guilds_by_name": "GuildSearchResults",
    "get_guilds_by_criteria": "GuildSearchResults",
    "get_leaderboard": "LeaderboardResponse",
    "get_gac_leaderboard": "LeaderboardResponse",
    "get_guild_leaderboard": "GuildLeaderboardResponse",
    "get_events": "Events",
    "get_game_metadata": "GameMetadata",
    "get_metadata": "GameMetadata",
    "get_game_data": "GameData",
    "get_segmented_content": "SegmentedContentResponse",
}


@pytest.mark.parametrize("client", [SwgohComlink, SwgohComlinkAsync], ids=["sync", "async"])
@pytest.mark.parametrize(("method", "cls"), WIRE_RETURNS.items(), ids=WIRE_RETURNS)
def test_the_default_call_is_annotated_with_the_wire_class(client: type[Client], method: str, cls: str) -> None:
    """The first overload is the default call: enums=False and no decode_as. The others keep the old annotations."""
    default, *others = typing.get_overloads(getattr(client, method))
    signature = inspect.signature(default)
    assert signature.return_annotation == f"wire.{cls}"
    assert signature.parameters["enums"].annotation == "Literal[False]"
    assert signature.parameters["decode_as"].annotation == "None"
    assert hasattr(wire, cls) and hasattr(models, cls)
    assert [inspect.signature(other).return_annotation for other in others][-1] == "_T"
    assert all("wire." not in str(inspect.signature(other).return_annotation) for other in others)


def test_stripped_game_data_is_not_annotated_as_the_typed_dictionary() -> None:
    """strip_empty=True removes keys that wire.GameData requires, so only strip_empty=False is typed."""
    default = typing.get_overloads(SwgohComlink.get_game_data)[0]
    assert inspect.signature(default).parameters["strip_empty"].annotation == "Literal[False]"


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

        # A unit of the roster goes to the per-unit methods as it is; what they add is read from their result
        unit = player["rosterUnit"][0]
        assert_type(calc.calc_char_stats(unit), dict[str, Any])
        assert_type(calc.calc_ship_stats(unit, player["rosterUnit"]), dict[str, Any])
        assert_type(calc.calc_char_gp(unit), int)
        assert_type(calc.calc_ship_gp(unit, player["rosterUnit"]), int)
        assert_type(await acalc.acalc_char_stats(unit), dict[str, Any])
        assert_type(await acalc.acalc_ship_stats(unit, player["rosterUnit"]), dict[str, Any])
        assert_type(get_guild_activity(sync.get_guild("g")), GuildActivity)

    def _typecheck_typed_responses_feed_the_helpers(sync: SwgohComlink) -> None:
        """Collections of a typed response go to the helpers without a cast."""
        data = sync.get_game_data()
        assert_type(data["units"], list[wire.UnitDef])
        # A helper that returns some of the records it was given returns them as the type it was given.
        assert_type(get_playable_units(data["units"]), list[wire.UnitDef])
        assert_type(get_current_datacron_sets(data["datacronSet"]), list[wire.DatacronSet])
        plain: list[dict[str, Any]] = []
        assert_type(get_playable_units(plain), list[dict[str, Any]])

        get_unit_abilities(data["units"], data["skill"], data["ability"])
        get_raid_leaderboard_ids(data["campaign"])
        get_omicron_breakdown([sync.get_player(allycode=1)], data["skill"], data["units"], ability_list=data["ability"])
        get_game_config(sync.get_game_metadata(), "key")
        get_event_schedule(sync.get_events())

    async def _typecheck_every_get_method(sync: SwgohComlink, aio: SwgohComlinkAsync, flag: bool) -> None:
        """A method with a response class returns its typed dictionary; with decode_as, the type it was given."""
        assert_type(sync.get_events(), wire.Events)
        assert_type(sync.get_events()["gameEvent"][0]["id"], str)
        assert_type(sync.get_game_data(), wire.GameData)
        assert_type(sync.get_game_data(items="1", include_pve_units=False), wire.GameData)
        assert_type(await aio.get_game_metadata(), wire.GameMetadata)
        assert_type(sync.get_metadata(), wire.GameMetadata)
        assert_type(await aio.get_leaderboard(6, league="kyber", division=1), wire.LeaderboardResponse)
        assert_type(sync.get_gac_leaderboard(4), wire.LeaderboardResponse)
        assert_type(sync.get_player_arena(allycode=1), wire.PlayerArenaProfile)
        assert_type(await aio.get_arena(allycode=1, player_details_only=True), wire.PlayerArenaProfile)
        assert_type(sync.get_guilds_by_name("n"), wire.GuildSearchResults)
        assert_type(await aio.get_guilds_by_criteria({}), wire.GuildSearchResults)
        assert_type(sync.get_guild_leaderboard([]), wire.GuildLeaderboardResponse)
        assert_type(await aio.get_segmented_content(), wire.SegmentedContentResponse)

        # Not described by the TypedDicts: enum names, and game data with its empty collections removed
        assert_type(sync.get_events(enums=True), dict[str, list[Any]])
        assert_type(sync.get_game_data(enums=flag), dict[str, Any])
        assert_type(sync.get_game_data(strip_empty=True), dict[str, Any])
        assert_type(await aio.get_game_data(strip_empty=flag), dict[str, Any])
        assert_type(await aio.get_game_metadata(enums=True), dict[str, Any])
        assert_type(sync.get_leaderboard(4, enums=True), dict[str, Any])
        assert_type(sync.get_player_arena(allycode=1, enums=True), dict[str, Any])
        assert_type(sync.get_guilds_by_name("n", enums=True), dict[str, Any])
        assert_type(sync.get_guilds_by_criteria({}, enums=flag), dict[str, Any])
        assert_type(sync.get_guild_leaderboard([], enums=True), dict[str, Any])
        assert_type(sync.get_segmented_content(enums=True), dict[str, Any])

        # No response class
        assert_type(sync.get_unit_stats([]), list[Any] | dict[str, Any])
        assert_type(sync.get_enums(), dict[str, Any])
        assert_type(sync.get_localization(), dict[str, Any])

        assert_type(sync.get_player_arena(allycode=1, decode_as=models.PlayerArenaProfile), models.PlayerArenaProfile)
        assert_type(sync.get_arena(allycode=1, decode_as=models.PlayerArenaProfile), models.PlayerArenaProfile)
        assert_type(sync.get_guilds_by_name("n", decode_as=models.GuildSearchResults), models.GuildSearchResults)
        assert_type(sync.get_guilds_by_criteria({}, decode_as=models.GuildSearchResults), models.GuildSearchResults)
        assert_type(sync.get_leaderboard(4, decode_as=models.LeaderboardResponse), models.LeaderboardResponse)
        assert_type(
            sync.get_guild_leaderboard([], decode_as=models.GuildLeaderboardResponse), models.GuildLeaderboardResponse
        )
        assert_type(sync.get_events(decode_as=models.Events), models.Events)
        assert_type(await aio.get_game_metadata(decode_as=models.GameMetadata), models.GameMetadata)
        assert_type(await aio.get_game_data(decode_as=models.GameData), models.GameData)
        assert_type((await aio.get_game_data(decode_as=models.GameData)).units[0].base_id, str)
        assert_type(
            await aio.get_segmented_content(decode_as=models.SegmentedContentResponse), models.SegmentedContentResponse
        )
        # A generic alias is a type too
        assert_type(await aio.get_localization(unzip=True, decode_as=dict[str, str]), dict[str, str])
        assert_type(sync.get_enums(decode_as=dict[str, dict[str, int]]), dict[str, dict[str, int]])
        assert_type(sync.get_unit_stats([], decode_as=list[StatUnit]), list[StatUnit])
