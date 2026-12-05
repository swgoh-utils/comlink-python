# coding=utf-8
"""Name resolution for the ``items`` argument of ``get_game_data``.

A misspelt or wrong-case collection name used to resolve to ``None`` and silently send ``-1`` (every collection).
These tests pin the 2.10 behaviour: case-insensitive resolution, a deprecation warning for names that still do not
resolve, and a ``Constants.get_names()`` that lists only names ``Constants.get()`` accepts.
"""

from __future__ import annotations

import warnings
from typing import Any

import pytest

from swgoh_comlink._base import SwgohComlinkBase
from swgoh_comlink.exceptions import SwgohComlinkDeprecationWarning, SwgohComlinkTypeError, SwgohComlinkValueError
from swgoh_comlink.helpers import Constants, DataItems
from swgoh_comlink.helpers._constants import _LEGACY_NAME_MAP

# Every name that ``Constants.get()`` resolved on 2.9, with the value it returned. Captured from the unmodified code.
RESOLVABLE_ON_2_9: dict[str, str] = {
    "ABILITY": "2097152",
    "ABILITY_DECISION_TREE": "1099511627776",
    "ALL": "-1",
    "ARTIFACT_DEFINITION": "549755813888",
    "ARTIFACT_TIER_DEFINITION": "549755813888",
    "AbilityDecisionTrees": "1099511627776",
    "AbilityDefinitions": "2097152",
    "AccountLinking": "562949953421312",
    "AllTables": "32",
    "BATTLE_ENVIRONMENTS": "64",
    "BATTLE_TARGETING_RULE": "4096",
    "BattleEffectDefinitions": "16",
    "BattleTargetingRules": "4096",
    "BattleTargetingSets": "256",
    "CALENDAR_CATEGORY_DEFINITION": "17592186044416",
    "CAMPAIGN": "274877906944",
    "CATEGORY": "1",
    "CHALLENGE": "8388608",
    "CHALLENGE_STYLE": "8388608",
    "CONQUEST": "549755813888",
    "CONQUEST_DEFINITION": "549755813888",
    "CONQUEST_MISSION": "549755813888",
    "CONSUMABLE_DEFINITION": "549755813888",
    "CONSUMABLE_TIER_DEFINITION": "549755813888",
    "CONSUMABLE_TYPE": "549755813888",
    "COOLDOWN": "2147483648",
    "CalendarCategories": "17592186044416",
    "CampaignDefinitions": "274877906944",
    "CategoryDefinitions": "1",
    "Challenge": "8388608",
    "Conquest": "549755813888",
    "CooldownDefinitions": "2147483648",
    "CraftingMaterialDefinitions": "16384",
    "DAILY_ACTION_CAP": "4294967296",
    "DAILY_LOGIN_REWARD_DEFINITION": "8796093022208",
    "DATACRON": "70368744177664",
    "DATACRON_AFFIX_TEMPLATE_SET": "70368744177664",
    "DATACRON_HELP_ENTRY": "70368744177664",
    "DATACRON_SET": "70368744177664",
    "DATACRON_TEMPLATE": "70368744177664",
    "DISPLAYABLE_ENEMY": "140737488355328",
    "DailyActionCapDefinitions": "4294967296",
    "DailyLoginRewardDefinitions": "8796093022208",
    "DatacronDefinitions": "70368744177664",
    "DisplayableEnemyDefinitions": "140737488355328",
    "EFFECT": "16",
    "EFFECT_ICON_PRIORITY": "524288",
    "ENERGY_REWARD": "8589934592",
    "ENVIRONMENT_COLLECTION": "262144",
    "EPISODE_DEFINITION": "281474976710656",
    "EQUIPMENT": "8",
    "ERA_DEFINITION": "2251799813685248",
    "EVENT_SAMPLING": "128",
    "EnergyRewards": "8589934592",
    "EnvironmentCollections": "262144",
    "EnvironmentDefinitions": "64",
    "EpisodeDefinition": "281474976710656",
    "EpisodeDefinitions": "281474976710656",
    "EquipmentDefinitions": "8",
    "EraDefinitions": "2251799813685248",
    "EventSampling": "128",
    "GALACTIC_BUNDLE": "34359738368",
    "GUILD": "536870912",
    "GUILD_BANNER": "2048",
    "GUILD_EXCHANGE_ITEM": "536870912",
    "GUILD_RAID": "536870912",
    "GUILD_RAID_GLOBAL_CONFIG": "536870912",
    "GalacticBundleDefinitions": "34359738368",
    "Guild": "536870912",
    "GuildBannerDefinition": "2048",
    "LIGHTSPEED_TOKEN": "1125899906842624",
    "LINKED_STORE_ITEM": "34359738368",
    "LINKING_REWARD": "562949953421312",
    "LinkingReward": "562949953421312",
    "MATERIAL": "16384",
    "MOD_RECOMMENDATION": "134217728",
    "MYSTERY_BOX": "1073741824",
    "MYSTERY_STAT_MOD": "1073741824",
    "ModRecommendations": "134217728",
    "Mystery": "1073741824",
    "NONE": "0",
    "None": "0",
    "OVERCHARGE": "4503599627370496",
    "OVERCHARGE_DEFINITION": "4503599627370496",
    "OVERCHARGE_POINT_MISSION_LOOKUP": "4503599627370496",
    "OVERCHARGE_STAT_GROUP": "4503599627370496",
    "Overcharge": "4503599627370496",
    "PERSISTENT_VFX": "8192",
    "PLAYER_PORTRAIT": "65536",
    "PLAYER_TITLE": "32768",
    "POWER_UP_BUNDLE": "1024",
    "PersistentEffectPriorities": "524288",
    "PersistentVFX": "8192",
    "PlayerPortraitDefinitions": "65536",
    "PlayerTitleDefinitions": "32768",
    "PowerUpBundles": "1024",
    "RAID_CONFIG": "536870912",
    "RECIPE": "67108864",
    "RECOMMENDED_SQUAD": "2199023255552",
    "RELIC_OFFSET": "2",
    "RELIC_TIER_DEFINITION": "68719476736",
    "REQUIREMENT": "512",
    "RecipeDefinitions": "67108864",
    "RecommendedSquads": "2199023255552",
    "RelicTierDefinitions": "68719476736",
    "Requirements": "512",
    "SAVED_SQUAD_CONFIG": "536870912",
    "SCAVENGER_CONVERSION_SET": "268435456",
    "SEASON_DEFINITION": "536870912",
    "SEASON_DIVISION_DEFINITION": "536870912",
    "SEASON_LEAGUE_DEFINITION": "536870912",
    "SEASON_REWARD_TABLE": "536870912",
    "SEGMENT1": "2097151",
    "SEGMENT2": "1125968624222208",
    "SEGMENT3": "206158430208",
    "SEGMENT4": "7881024469991424",
    "SKILL": "4",
    "SOCIAL_STATUS": "1048576",
    "STARTER_GUILD": "536870912",
    "STAT_MOD": "33554432",
    "STAT_MOD_SET": "33554432",
    "STAT_PROGRESSION": "4194304",
    "ScavengerConversionSets": "268435456",
    "Segment1": "2097151",
    "Segment2": "1125968624222208",
    "Segment3": "206158430208",
    "Segment4": "7881024469991424",
    "SkillDefinitions": "4",
    "SocialStatus": "1048576",
    "StatMod": "33554432",
    "StatProgression": "4194304",
    "TABLE": "32",
    "TARGETING_SET": "256",
    "TERRITORY_BATTLE_DEFINITION": "536870912",
    "TERRITORY_TOURNAMENT_DAILY_REWARD_TABLE": "35184372088832",
    "TERRITORY_TOURNAMENT_DEFINITION": "536870912",
    "TERRITORY_TOURNAMENT_DIVISION_DEFINITION": "536870912",
    "TERRITORY_TOURNAMENT_LEAGUE_DEFINITION": "536870912",
    "TERRITORY_WAR_DEFINITION": "536870912",
    "TIME_ZONE_CHANGE_CONFIG": "131072",
    "TerritoryTournamentDailyRewards": "35184372088832",
    "TimeZoneChangeConfig": "131072",
    "UBSUpdate": "2150109456",
    "UBS_UPDATE": "2150109456",
    "UNITS": "137438953472",
    "UNIT_GUIDE_DEFINITION": "17179869184",
    "UNIT_GUIDE_LAYOUT": "4398046511104",
    "UNLOCK_ANNOUNCEMENT_DEFINITION": "2",
    "UnitDefinitions": "137438953472",
    "UnitGuideDefinitions": "17179869184",
    "UnitGuideLayouts": "4398046511104",
    "UnlockAnnouncements": "2",
    "WAR_DEFINITION": "16777216",
    "WarDefinitions": "16777216",
    "XP_TABLE": "32",
}

# ``Constants.get_names()`` on 2.9 with the unresolvable names removed, duplicates kept.
_ORDER_2_9: list[str] = [
    "RELIC_OFFSET",
    "Segment1",
    "Segment2",
    "Segment3",
    "Segment4",
    "ALL",
    "None",
    "CategoryDefinitions",
    "UnlockAnnouncements",
    "SkillDefinitions",
    "EquipmentDefinitions",
    "BattleEffectDefinitions",
    "AllTables",
    "EnvironmentDefinitions",
    "EventSampling",
    "BattleTargetingSets",
    "Requirements",
    "PowerUpBundles",
    "GuildBannerDefinition",
    "BattleTargetingRules",
    "PersistentVFX",
    "CraftingMaterialDefinitions",
    "PlayerTitleDefinitions",
    "PlayerPortraitDefinitions",
    "TimeZoneChangeConfig",
    "EnvironmentCollections",
    "PersistentEffectPriorities",
    "SocialStatus",
    "AbilityDefinitions",
    "StatProgression",
    "Challenge",
    "WarDefinitions",
    "StatMod",
    "RecipeDefinitions",
    "ModRecommendations",
    "ScavengerConversionSets",
    "Guild",
    "Mystery",
    "CooldownDefinitions",
    "UBSUpdate",
    "DailyActionCapDefinitions",
    "EnergyRewards",
    "UnitGuideDefinitions",
    "GalacticBundleDefinitions",
    "RelicTierDefinitions",
    "UnitDefinitions",
    "CampaignDefinitions",
    "Conquest",
    "AbilityDecisionTrees",
    "RecommendedSquads",
    "UnitGuideLayouts",
    "DailyLoginRewardDefinitions",
    "CalendarCategories",
    "TerritoryTournamentDailyRewards",
    "DatacronDefinitions",
    "DisplayableEnemyDefinitions",
    "EpisodeDefinition",
    "EpisodeDefinitions",
    "EraDefinitions",
    "Overcharge",
    "LinkingReward",
    "AccountLinking",
    "ALL",
    "NONE",
    "CATEGORY",
    "UNLOCK_ANNOUNCEMENT_DEFINITION",
    "SKILL",
    "EQUIPMENT",
    "EFFECT",
    "XP_TABLE",
    "TABLE",
    "BATTLE_ENVIRONMENTS",
    "EVENT_SAMPLING",
    "TARGETING_SET",
    "REQUIREMENT",
    "POWER_UP_BUNDLE",
    "GUILD_BANNER",
    "BATTLE_TARGETING_RULE",
    "PERSISTENT_VFX",
    "MATERIAL",
    "PLAYER_TITLE",
    "PLAYER_PORTRAIT",
    "TIME_ZONE_CHANGE_CONFIG",
    "ENVIRONMENT_COLLECTION",
    "EFFECT_ICON_PRIORITY",
    "SOCIAL_STATUS",
    "ABILITY",
    "STAT_PROGRESSION",
    "CHALLENGE",
    "CHALLENGE_STYLE",
    "WAR_DEFINITION",
    "STAT_MOD_SET",
    "STAT_MOD",
    "RECIPE",
    "MOD_RECOMMENDATION",
    "SCAVENGER_CONVERSION_SET",
    "GUILD",
    "RAID_CONFIG",
    "GUILD_RAID",
    "GUILD_EXCHANGE_ITEM",
    "TERRITORY_BATTLE_DEFINITION",
    "TERRITORY_WAR_DEFINITION",
    "STARTER_GUILD",
    "TERRITORY_TOURNAMENT_DEFINITION",
    "SEASON_DEFINITION",
    "SEASON_LEAGUE_DEFINITION",
    "SEASON_DIVISION_DEFINITION",
    "SEASON_REWARD_TABLE",
    "TERRITORY_TOURNAMENT_LEAGUE_DEFINITION",
    "TERRITORY_TOURNAMENT_DIVISION_DEFINITION",
    "SAVED_SQUAD_CONFIG",
    "GUILD_RAID_GLOBAL_CONFIG",
    "MYSTERY_BOX",
    "MYSTERY_STAT_MOD",
    "COOLDOWN",
    "UBS_UPDATE",
    "DAILY_ACTION_CAP",
    "ENERGY_REWARD",
    "UNIT_GUIDE_DEFINITION",
    "GALACTIC_BUNDLE",
    "LINKED_STORE_ITEM",
    "RELIC_TIER_DEFINITION",
    "UNITS",
    "CAMPAIGN",
    "CONQUEST",
    "CONQUEST_DEFINITION",
    "CONQUEST_MISSION",
    "ARTIFACT_DEFINITION",
    "CONSUMABLE_DEFINITION",
    "CONSUMABLE_TYPE",
    "ARTIFACT_TIER_DEFINITION",
    "CONSUMABLE_TIER_DEFINITION",
    "ABILITY_DECISION_TREE",
    "RECOMMENDED_SQUAD",
    "UNIT_GUIDE_LAYOUT",
    "DAILY_LOGIN_REWARD_DEFINITION",
    "CALENDAR_CATEGORY_DEFINITION",
    "TERRITORY_TOURNAMENT_DAILY_REWARD_TABLE",
    "DATACRON",
    "DATACRON_SET",
    "DATACRON_TEMPLATE",
    "DATACRON_AFFIX_TEMPLATE_SET",
    "DATACRON_HELP_ENTRY",
    "DISPLAYABLE_ENEMY",
    "EPISODE_DEFINITION",
    "LINKING_REWARD",
    "LIGHTSPEED_TOKEN",
    "ERA_DEFINITION",
    "OVERCHARGE",
    "OVERCHARGE_DEFINITION",
    "OVERCHARGE_STAT_GROUP",
    "OVERCHARGE_POINT_MISSION_LOOKUP",
    "SEGMENT1",
    "SEGMENT2",
    "SEGMENT3",
    "SEGMENT4",
]

# ``Constants.get_names()`` on 2.9 also listed these, though ``Constants.get()`` returns ``None`` for them.
LISTED_BUT_UNRESOLVABLE: tuple[str, ...] = (
    "MAX_VALUES",
    "LEAGUES",
    "DIVISIONS",
    "RELIC_TIERS",
    "STAT_ENUMS",
    "UNIT_STAT_ENUMS_MAP",
    "STATS",
    "MOD_SET_IDS",
    "MOD_SLOTS",
    "UNIT_RARITY",
    "UNIT_RARITY_NAMES",
    "LANGUAGES",
    "OMICRON_MODE",
)


def _payload(items: Any) -> dict[str, Any]:
    return SwgohComlinkBase._build_game_data_payload(game_version="1.0", items=items)


def _items_of(items: Any) -> str:
    return _payload(items)["payload"]["items"]


class TestConstantsGet:
    def test_every_name_resolvable_on_2_9_gives_the_same_value(self) -> None:
        now = {name: Constants.get(name) for name in RESOLVABLE_ON_2_9}
        assert now == RESOLVABLE_ON_2_9

    def test_table_covers_every_name_resolvable_today(self) -> None:
        assert {n for n in set(Constants.get_names()) if Constants.get(n) is not None} == set(RESOLVABLE_ON_2_9)

    @pytest.mark.parametrize("name", list(DataItems.members()))
    def test_data_items_names_are_case_insensitive(self, name: str) -> None:
        expected = Constants.get(name)
        assert expected is not None
        assert Constants.get(name.lower()) == expected
        assert Constants.get(name.title()) == expected
        assert Constants.get(name.swapcase()) == expected

    @pytest.mark.parametrize("name", list(_LEGACY_NAME_MAP))
    def test_legacy_names_are_case_insensitive(self, name: str) -> None:
        expected = Constants.get(name)
        assert expected is not None
        assert Constants.get(name.lower()) == expected
        assert Constants.get(name.upper()) == expected

    def test_issue_examples(self) -> None:
        assert Constants.get("units") == Constants.get("UNITS") == "137438953472"
        assert Constants.get("UNITS") == "137438953472"
        assert Constants.get("unitdefinitions") == "137438953472"

    def test_own_numeric_attributes_are_case_insensitive(self) -> None:
        assert Constants.get("segment1") == str(Constants.Segment1)
        assert Constants.get("relic_offset") == "2"

    def test_case_folding_never_merges_names_with_different_values(self) -> None:
        by_folded: dict[str, set[str]] = {}
        for name, value in RESOLVABLE_ON_2_9.items():
            by_folded.setdefault(name.casefold(), set()).add(value)
        assert all(len(values) == 1 for values in by_folded.values())

    @pytest.mark.parametrize("name", ["Unitz", "nonexistent", "", " units", "UNITS ", "TotallyFakeItem"])
    def test_unknown_string_still_returns_none(self, name: str) -> None:
        assert Constants.get(name) is None

    @pytest.mark.parametrize("name", LISTED_BUT_UNRESOLVABLE)
    def test_lookup_tables_are_not_collection_names(self, name: str) -> None:
        assert Constants.get(name) is None
        assert Constants.get(name.lower()) is None

    @pytest.mark.parametrize("bad", [5, 1.5, None, b"UNITS", DataItems.UNITS, ["UNITS"], True])
    def test_non_string_raises_library_type_error(self, bad: Any) -> None:
        with pytest.raises(SwgohComlinkTypeError, match="str"):
            Constants.get(bad)

    def test_non_string_error_is_still_a_type_error(self) -> None:
        bad: Any = 5
        with pytest.raises(TypeError):
            Constants.get(bad)


class TestConstantsGetNames:
    def test_every_listed_name_resolves(self) -> None:
        assert [n for n in Constants.get_names() if Constants.get(n) is None] == []

    def test_no_duplicates(self) -> None:
        names = Constants.get_names()
        assert len(names) == len(set(names))
        assert names.count("ALL") == 1

    @pytest.mark.parametrize("name", LISTED_BUT_UNRESOLVABLE)
    def test_lookup_tables_are_not_listed(self, name: str) -> None:
        assert name not in Constants.get_names()

    def test_lists_every_name_that_resolved_on_2_9_in_the_same_order(self) -> None:
        # The 2.9 order: own attributes, then the legacy map, then DataItems members; first occurrence wins.
        expected = list(dict.fromkeys(_ORDER_2_9))
        assert Constants.get_names() == expected

    def test_still_lists_representative_names(self) -> None:
        assert {"RELIC_OFFSET", "Segment1", "UnitDefinitions", "UNITS", "ALL"} <= set(Constants.get_names())


class TestUnresolvedItemsName:
    @pytest.mark.parametrize("name", ["Unitz", "nonexistent", "unit definitions", "UNITS "])
    def test_still_sends_all_collections_but_warns(self, name: str) -> None:
        with pytest.warns(SwgohComlinkDeprecationWarning) as record:
            assert _items_of(name) == "-1"
        assert len(record) == 1

    def test_warning_names_the_input_and_the_consequence(self) -> None:
        with pytest.warns(SwgohComlinkDeprecationWarning) as record:
            _items_of("Unitz")
        message = str(record[0].message)
        assert "'Unitz'" in message
        assert "ALL" in message
        assert "v3" in message
        assert "error" in message

    def test_warning_lists_close_matches_ignoring_case(self) -> None:
        with pytest.warns(SwgohComlinkDeprecationWarning) as record:
            _items_of("Unitz")
        message = str(record[0].message)
        assert "UNITS" in message
        assert "Did you mean" in message

    def test_warning_without_close_matches_still_explains(self) -> None:
        with pytest.warns(SwgohComlinkDeprecationWarning, match="'qqqqqqqq'") as record:
            _items_of("qqqqqqqq")
        assert "Did you mean" not in str(record[0].message)

    def test_warning_is_attributed_to_the_calling_file(self) -> None:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            _items_of("Unitz")
        assert len(caught) == 1
        assert issubclass(caught[0].category, SwgohComlinkDeprecationWarning)
        assert caught[0].filename == __file__

    @pytest.mark.parametrize("name", [*RESOLVABLE_ON_2_9, *(n.lower() for n in RESOLVABLE_ON_2_9)])
    def test_no_warning_for_valid_names_in_any_case(self, name: str) -> None:
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            expected = Constants.get(name)
            assert expected is not None
            assert _items_of(name) == expected

    @pytest.mark.parametrize("name", ["UNITS", "units", "Units", "uNiTs", "UnitDefinitions", "unitdefinitions"])
    def test_wrong_case_name_selects_one_collection(self, name: str) -> None:
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            assert _items_of(name) == "137438953472"


class TestItemsPathsUnchanged:
    @pytest.mark.parametrize(
        ("items", "expected"),
        [
            (DataItems.UNITS, "137438953472"),
            (DataItems.UNITS | DataItems.SKILL, str(2**37 | 4)),
            (DataItems.ALL, "-1"),
            (4, "4"),
            (-1, "-1"),
            ("4", "4"),
            ("-1", "-1"),
            ("206196178989", "206196178989"),
        ],
    )
    def test_numeric_paths_send_the_same_value_without_warning(self, items: Any, expected: str) -> None:
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            assert _items_of(items) == expected

    @pytest.mark.parametrize("items", [None, "", 0])
    def test_empty_items_fall_back_to_request_segment(self, items: Any) -> None:
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            payload = SwgohComlinkBase._build_game_data_payload(game_version="1.0", items=items, request_segment=3)
        assert payload["payload"]["requestSegment"] == 3
        assert "items" not in payload["payload"]

    @pytest.mark.parametrize("segment", [-1, 5])
    def test_request_segment_range_is_still_checked(self, segment: int) -> None:
        with pytest.raises(SwgohComlinkValueError, match="request_segment"):
            SwgohComlinkBase._build_game_data_payload(game_version="1.0", request_segment=segment)
