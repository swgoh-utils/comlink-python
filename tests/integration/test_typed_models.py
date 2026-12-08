"""Every generated model, decoded from a live Comlink response.

The models are generated from Comlink's OpenAPI description by rules that the description itself does not
state: a 64-bit integer is a string, a list is never null, a nested object can be null. Decoding is strict, so
one value that breaks a rule fails the whole call. The unit tests can only check the rules against recorded
responses, and there are recordings for five of the ten endpoints. These tests check all ten against the real
service, once per client.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

import pytest

from swgoh_comlink import models

from .conftest import TEST_ALLYCODE, Client

pytestmark = pytest.mark.integration

Call = Callable[..., Awaitable[Any]]

# The Territory War leaderboard of the current month, as in examples/Sync/get_guild_leaderboard.py.
GUILD_LEADERBOARD_ID = [{"leaderboardType": 5, "defId": "TERRITORY_WAR_LEADERBOARD", "monthOffset": 0}]


@pytest.mark.parametrize(
    ("method", "args", "model"),
    [
        pytest.param("get_player", {"allycode": TEST_ALLYCODE}, models.PlayerProfile, id="player"),
        pytest.param("get_player_arena", {"allycode": TEST_ALLYCODE}, models.PlayerArenaProfile, id="playerArena"),
        pytest.param("get_guilds_by_name", {"name": "guild", "count": 1}, models.GuildSearchResults, id="getGuilds"),
        pytest.param(
            "get_leaderboard",
            {"leaderboard_type": 6, "league": "kyber", "division": 1},
            models.LeaderboardResponse,
            id="getLeaderboard",
        ),
        pytest.param(
            "get_guild_leaderboard",
            {"leaderboard_id": GUILD_LEADERBOARD_ID, "count": 5},
            models.GuildLeaderboardResponse,
            id="getGuildLeaderboard",
        ),
        pytest.param("get_events", {}, models.Events, id="getEvents"),
        pytest.param("get_game_metadata", {}, models.GameMetadata, id="metadata"),
        pytest.param("get_segmented_content", {}, models.SegmentedContentResponse, id="getSegmentedContent"),
    ],
)
async def test_a_response_decodes_into_its_generated_model(
    comlink: Client, call: Call, method: str, args: dict[str, Any], model: type[Any]
) -> None:
    """A value that breaks one of the generator's rules raises ``SwgohComlinkDecodeError`` naming where."""
    decoded = await call(comlink, method, **args, decode_as=model)
    assert isinstance(decoded, model)
    assert decoded != model(), "the response should fill at least one attribute"


async def test_a_guild_decodes_into_its_generated_model(comlink: Client, call: Call) -> None:
    player = await call(comlink, "get_player", allycode=TEST_ALLYCODE, decode_as=models.PlayerProfile)
    if not player.guild_id:
        pytest.skip("the test player is not in a guild")
    guild = await call(comlink, "get_guild", player.guild_id, decode_as=models.Guild)
    assert isinstance(guild, models.Guild)
    assert guild.member, "a guild has members"


async def test_game_data_decodes_into_its_generated_model(comlink: Client, call: Call) -> None:
    """One collection is requested, as in ``test_get_game_data_filtered``: every other one comes back empty or null."""
    equipment_only = (await call(comlink, "get_enums"))["GameDataItemsEnum"]["EquipmentDefinitions"]
    game_data = await call(comlink, "get_game_data", items=equipment_only, decode_as=models.GameData)
    assert isinstance(game_data, models.GameData)
    assert game_data.equipment, "the requested collection should be populated"
    assert not game_data.units, "every unrequested collection should be empty"
