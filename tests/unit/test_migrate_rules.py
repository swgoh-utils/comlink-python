"""The swgoh-migrate rules: what each one flags, what it leaves alone, and what it tells the reader to do."""

from __future__ import annotations

from dataclasses import FrozenInstanceError
from pathlib import Path
from typing import Any, cast

import pytest

from swgoh_comlink.helpers import Constants, DataItems
from swgoh_comlink.helpers._constants import _LEGACY_NAME_MAP
from swgoh_comlink.migrate import main
from swgoh_comlink.migrate._rules import CAMEL_CASE_METHODS, RULES, MigrationRule
from swgoh_comlink.migrate._scanner import scan_file
from tests.unit.support import finding_hits, finding_ids, scan_source

# DEP010 and the httpx rules apply only to files that import swgoh_comlink, in either form.
USES_COMLINK = "import swgoh_comlink\n"
USES_COMLINK_CLIENT = "from swgoh_comlink import SwgohComlink\n"


# ── The rule table ──────────────────────────────────────────────────────


def test_a_rule_is_frozen() -> None:
    rule = MigrationRule(id="T", pattern="p", severity="INFO", message="m", suggestion="s")
    with pytest.raises(FrozenInstanceError):
        cast(Any, rule).id = "NEW"


def test_existing_rules_keep_their_ids_and_severities() -> None:
    severities = {rule.id: rule.severity for rule in RULES}
    assert severities == {
        "DEP001": "INFO",
        "DEP002": "WARNING",
        "DEP003": "WARNING",
        "DEP004": "WARNING",
        "DEP005": "INFO",
        "DEP010": "ERROR",
        "DEP011": "INFO",
        "DEP012": "INFO",
        "DEP013": "INFO",
        "DEP020": "INFO",
        "DEP021": "INFO",
        "DEP022": "INFO",
        "DEP030": "INFO",
        "DEP040": "INFO",
        "DEP041": "WARNING",
        "DEP042": "INFO",
        "DEP050": "WARNING",
        "DEP051": "WARNING",
        "DEP052": "WARNING",
        "DEP060": "WARNING",
    }


def test_requests_rules_no_longer_suggest_httpx() -> None:
    by_id = {rule.id: rule for rule in RULES}
    assert "httpx2" in by_id["DEP002"].suggestion
    assert "SwgohComlinkException" in by_id["DEP003"].suggestion
    assert "httpx." not in by_id["DEP003"].suggestion


# ── DEP001: importing Constants ─────────────────────────────────────────


def test_import_of_constants_among_several_names_is_found(tmp_path: Path) -> None:
    assert finding_ids(tmp_path, "from swgoh_comlink.helpers import DataItems, Constants\n") == {"DEP001"}


# ── DEP004: get_logger(log_level=) ──────────────────────────────────────


@pytest.mark.parametrize(
    ("source", "found"),
    [
        ("get_logger('x', log_level=10)\n", True),
        ("log = get_logger(__name__, log_level=logging.DEBUG)\n", True),
        ("get_logger(name=f(a, (b)), log_level=2)\n", True),
        ("get_logger(f(g(h())), log_level=2)\n", True),
        ("get_logger(\n    'x',\n    log_level=10,\n)\n", True),
        ("get_logger('(', log_level=10)\n", True),
        ("get_logger('x')\n", False),
        ("get_logger('x', mylog_level=1)\n", False),
        ("get_logger('x')\nlog_level = 1\n", False),
        ("x = [" + "get_logger(), " * 50 + "]\n", False),
        ("get_logger(" * 50 + "\n", False),
    ],
)
def test_dep004_finds_log_level_among_the_call_arguments(tmp_path: Path, source: str, found: bool) -> None:
    assert ("DEP004" in finding_ids(tmp_path, source)) is found


def test_dep004_pattern_has_no_unbounded_wildcard() -> None:
    [rule] = [rule for rule in RULES if rule.id == "DEP004"]
    assert ".+" not in rule.pattern
    assert ".*" not in rule.pattern


# ── DEP010 / DEP012: legacy Constants names ─────────────────────────────


@pytest.mark.parametrize("name", sorted(set(_LEGACY_NAME_MAP) - {"None"}))
def test_every_legacy_name_is_an_error_as_an_attribute(tmp_path: Path, name: str) -> None:
    with pytest.raises(AttributeError):
        getattr(Constants, name)
    [finding] = scan_source(tmp_path, f"{USES_COMLINK}value = Constants.{name}\n")
    assert (finding.line_number, finding.rule.id, finding.rule.severity) == (2, "DEP010", "ERROR")
    assert "AttributeError" in finding.rule.message
    member = _LEGACY_NAME_MAP[name]
    assert f"DataItems.{member}" in finding.rule.suggestion
    assert DataItems[member] is not None


# The table above takes its names and replacements from the library's own map. These rows are written out by
# hand, so a wrong entry in the map, or a suggestion that stops naming the replacement, fails here.
@pytest.mark.parametrize(
    ("name", "suggestion"),
    [
        pytest.param(
            "UnitDefinitions",
            'Use DataItems.UNITS, or Constants.get("UnitDefinitions") where the name is a string.',
            id="UnitDefinitions",
        ),
        pytest.param(
            "AllTables",
            'Use DataItems.XP_TABLE, or Constants.get("AllTables") where the name is a string.',
            id="AllTables",
        ),
        pytest.param(
            "PersistentEffectPriorities",
            'Use DataItems.EFFECT_ICON_PRIORITY, or Constants.get("PersistentEffectPriorities") where the name is '
            "a string.",
            id="PersistentEffectPriorities",
        ),
        # The one name with a rule that is not in the map: there is nothing to rename it to.
        pytest.param("Help", "Remove the reference: there is no Help collection.", id="Help-not-in-the-map"),
    ],
)
def test_a_legacy_name_is_an_error_that_names_its_replacement(tmp_path: Path, name: str, suggestion: str) -> None:
    with pytest.raises(AttributeError):
        getattr(Constants, name)
    [finding] = scan_source(tmp_path, f"{USES_COMLINK}value = Constants.{name}\n")
    assert (finding.line_number, finding.rule.id, finding.rule.severity) == (2, "DEP010", "ERROR")
    assert finding.rule.suggestion == suggestion


def test_dep010_rules_are_generated_from_the_legacy_name_map() -> None:
    dep010 = [rule for rule in RULES if rule.id == "DEP010"]
    # "None" is skipped (Constants.None is a syntax error); "Help" is added by hand.
    assert len(dep010) == len(_LEGACY_NAME_MAP)
    assert {rule.severity for rule in dep010} == {"ERROR"}


# The names the DEP010 rule of v2.9 listed, copied from its pattern.
V29_DEP010_NAMES = [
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
    "LinkingReward",
    "Help",
    "UBSUpdate",
]


def test_every_name_the_v29_rule_covered_is_still_an_error() -> None:
    """Every name of the map is scanned by the table above, and "Help" by the hand-written rows.

    So a v2.9 name stops being reported only by leaving the map, which fails here.
    """
    assert len(V29_DEP010_NAMES) == len(set(V29_DEP010_NAMES)) == 52
    assert set(V29_DEP010_NAMES) - set(_LEGACY_NAME_MAP) == {"Help"}


def test_dep010_ignores_files_that_do_not_import_swgoh_comlink(tmp_path: Path) -> None:
    source = "class Constants:\n    ALL = 1\n\n\nvalue = Constants.ALL\nother = AppConstants.Guild\n"
    path = tmp_path / "code.py"
    path.write_text(source)
    assert scan_file(path) == []
    assert main([str(path)]) == 0


@pytest.mark.parametrize(
    ("line", "found"),
    [
        ("a = Constants.Guild\n", True),
        ("a = helpers.Constants.Guild\n", True),
        ("a = AppConstants.Guild\n", False),
        ("a = MyConstants.ALL\n", False),
        ("a = (Constants.Guild)\n", True),
    ],
)
def test_dep010_matches_only_the_name_constants(tmp_path: Path, line: str, found: bool) -> None:
    assert ("DEP010" in finding_ids(tmp_path, USES_COMLINK + line)) is found


@pytest.mark.parametrize(
    "source",
    [
        "import swgoh_comlink.helpers as h\nvalue = h.Constants.Guild\n",
        "import swgoh_comlink\nvalue = swgoh_comlink.helpers.Constants.Guild\n",
        "import swgoh_comlink as sc\nvalue = sc.helpers.Constants.Guild\n",
    ],
    ids=["module-alias", "full-path", "package-alias"],
)
def test_dep010_finds_a_qualified_constants(tmp_path: Path, source: str) -> None:
    assert not hasattr(Constants, "Guild")
    assert finding_hits(tmp_path, source) == [(2, "DEP010")]


def test_dep010_does_not_match_a_longer_or_current_name(tmp_path: Path) -> None:
    source = f"{USES_COMLINK}a = Constants.UnitDefinitionsX\nb = Constants.Segment1\nc = DataItems.UNITS\n"
    assert finding_ids(tmp_path, source) == {"DEP011"}


@pytest.mark.parametrize("name", ["UnitDefinitions", "AccountLinking", "EraDefinitions"])
def test_constants_get_with_a_legacy_name_stays_informational(tmp_path: Path, name: str) -> None:
    assert Constants.get(name) is not None
    assert finding_hits(tmp_path, f'value = Constants.get("{name}")\n') == [(1, "DEP012")]


# ── DEP040 to DEP042: httpx -> httpx2 ───────────────────────────────────


@pytest.mark.parametrize(
    ("line", "rule_id"),
    [
        ("import httpx", "DEP040"),
        ("import httpx as h", "DEP040"),
        ("from httpx import Limits", "DEP040"),
        ("comlink = SwgohComlink(limits=httpx.Limits(keepalive_expiry=30))", "DEP041"),
        ("except httpx.HTTPStatusError:", "DEP041"),
        ("assert isinstance(e.response, httpx.Response)", "DEP041"),
        ("client.mount('http://', httpx.HTTPTransport(retries=2))", "DEP041"),
        ('logging.getLogger("httpx").setLevel(logging.WARNING)', "DEP042"),
        ("logging.getLogger('httpcore.http11').setLevel(logging.WARNING)", "DEP042"),
    ],
)
def test_flags_httpx_usage_next_to_swgoh_comlink(tmp_path: Path, line: str, rule_id: str) -> None:
    assert rule_id in finding_ids(tmp_path, USES_COMLINK_CLIENT + line + "\n")


@pytest.mark.parametrize(
    "line",
    [
        "import httpx2",
        "from httpx2 import Limits",
        "comlink = SwgohComlink(limits=httpx2.Limits(keepalive_expiry=30))",
        "except httpx2.HTTPStatusError:",
        'logging.getLogger("httpx2").setLevel(logging.WARNING)',
        'logging.getLogger("httpcore2").setLevel(logging.WARNING)',
    ],
)
def test_httpx2_usage_is_not_flagged(tmp_path: Path, line: str) -> None:
    assert not {"DEP040", "DEP041", "DEP042"} & finding_ids(tmp_path, USES_COMLINK_CLIENT + line + "\n")


def test_httpx_in_a_file_without_swgoh_comlink_is_not_flagged(tmp_path: Path) -> None:
    source = (
        "import httpx\n\n"
        "response = httpx.Client().get('https://example.org')\n"
        "assert isinstance(response, httpx.Response)\n"
    )
    assert not {"DEP040", "DEP041"} & finding_ids(tmp_path, source)


@pytest.mark.parametrize("import_line", ["import swgoh_comlink", "    from swgoh_comlink.exceptions import X"])
def test_any_swgoh_comlink_import_enables_the_rules(tmp_path: Path, import_line: str) -> None:
    assert "DEP040" in finding_ids(tmp_path, f"{import_line}\nimport httpx\n")


def test_logger_rule_needs_no_swgoh_comlink_import(tmp_path: Path) -> None:
    # Logging is often configured in its own module.
    assert "DEP042" in finding_ids(tmp_path, 'logging.getLogger("httpx").setLevel(logging.WARNING)\n')


# ── DEP050: camelCase method aliases ────────────────────────────────────


@pytest.mark.parametrize(("alias", "target"), sorted(CAMEL_CASE_METHODS.items()))
def test_each_camel_case_alias_call_is_flagged_with_its_replacement(tmp_path: Path, alias: str, target: str) -> None:
    [finding] = scan_source(tmp_path, f"result = comlink.{alias}(1)\n")
    assert (finding.rule.id, finding.rule.severity) == ("DEP050", "WARNING")
    assert finding.rule.message.startswith(f"{alias}()")
    assert f"{target}()" in finding.rule.suggestion


@pytest.mark.parametrize(
    "source",
    [
        "result = comlink.get_player(1)\n",
        "ref = comlink.getPlayer\n",
        'endpoint = "getPlayer"\n',
        "# comlink.getPlayer(1)\n",
        "text = 'comlink.getPlayer(1)'\n",
        "def getPlayer(self):\n    pass\n",
    ],
    ids=["snake-case", "no-call", "endpoint-string", "comment", "string", "definition"],
)
def test_camel_case_alias_negatives(tmp_path: Path, source: str) -> None:
    assert "DEP050" not in finding_ids(tmp_path, source)


def test_a_longer_alias_is_not_reported_as_its_prefix(tmp_path: Path) -> None:
    [finding] = scan_source(tmp_path, "comlink.getPlayerArena(1)\n")
    assert finding.rule.message.startswith("getPlayerArena()")


def test_an_unrelated_object_with_a_camel_case_method_is_flagged(tmp_path: Path) -> None:
    """Known false positive: the scanner cannot tell which object a method belongs to."""
    assert finding_ids(tmp_path, "score = game_api.getPlayer(42)\n") == {"DEP050"}


# ── DEP051: camelCase keywords ──────────────────────────────────────────


@pytest.mark.parametrize(
    ("source", "replacement"),
    [
        ("comlink.get_player_arena(allycode=1, playerDetailsOnly=True)\n", "player_details_only="),
        ("comlink.get_guild('g', includeRecent=True)\n", "include_recent_guild_activity_info="),
        ("comlink.get_guild(includeRecent = True)\n", "include_recent_guild_activity_info="),
    ],
)
def test_camel_case_keywords_are_flagged(tmp_path: Path, source: str, replacement: str) -> None:
    [finding] = scan_source(tmp_path, source)
    assert (finding.rule.id, finding.rule.severity) == ("DEP051", "WARNING")
    assert replacement in finding.rule.suggestion


@pytest.mark.parametrize(
    "source",
    [
        "comlink.get_guild('g', include_recent_guild_activity_info=True)\n",
        "legacy = {'includeRecent': True}\n",
        "includeRecent = True\n",
        "flag = playerDetailsOnly == other\n",
        "# comlink.get_guild('g', includeRecent=True)\n",
    ],
    ids=["real-name", "dict-key", "assignment", "comparison", "comment"],
)
def test_camel_case_keyword_negatives(tmp_path: Path, source: str) -> None:
    assert "DEP051" not in finding_ids(tmp_path, source)


def test_two_deprecated_spellings_on_one_line_give_two_findings(tmp_path: Path) -> None:
    assert finding_ids(tmp_path, "comlink.getPlayerArena(allycode=1, playerDetailsOnly=True)\n") == {"DEP050", "DEP051"}


# ── DEP052: get_name_spaces ─────────────────────────────────────────────


def test_get_name_spaces_is_flagged(tmp_path: Path) -> None:
    [finding] = scan_source(tmp_path, "spaces = comlink.get_name_spaces(only_compatible=True)\n")
    assert (finding.rule.id, finding.rule.severity) == ("DEP052", "WARNING")
    assert "Remove the call" in finding.rule.suggestion


@pytest.mark.parametrize("source", ["def get_name_spaces(self):\n    pass\n", "# comlink.get_name_spaces()\n"])
def test_get_name_spaces_negatives(tmp_path: Path, source: str) -> None:
    assert "DEP052" not in finding_ids(tmp_path, source)


# ── DEP060: legacy environment variable names ──────────────────────────


# The two names share the part of the pattern that recognises a read, so each way of reading is tried with one
# name, and the other name once.
@pytest.mark.parametrize(
    ("source", "name"),
    [
        pytest.param('key = os.environ["ACCESS_KEY"]\n', "ACCESS_KEY", id="subscript"),
        pytest.param("key = os.environ['ACCESS_KEY']\n", "ACCESS_KEY", id="subscript-single-quotes"),
        pytest.param('key = os.environ.get("ACCESS_KEY")\n', "ACCESS_KEY", id="environ-get"),
        pytest.param('key = os.environ.get("ACCESS_KEY", "")\n', "ACCESS_KEY", id="environ-get-with-default"),
        pytest.param('key = os.getenv("ACCESS_KEY")\n', "ACCESS_KEY", id="getenv"),
        pytest.param('key = environ[ "ACCESS_KEY" ]\n', "ACCESS_KEY", id="bare-environ-with-spaces"),
        pytest.param('key = os.getenv("SECRET_KEY")\n', "SECRET_KEY", id="the-other-name"),
    ],
)
def test_legacy_environment_variable_reads_are_flagged(tmp_path: Path, source: str, name: str) -> None:
    [finding] = scan_source(tmp_path, source)
    assert (finding.rule.id, finding.rule.severity) == ("DEP060", "WARNING")
    assert f"COMLINK_{name}" in finding.rule.suggestion


@pytest.mark.parametrize(
    "source",
    [
        'key = os.environ["COMLINK_ACCESS_KEY"]\n',
        'key = os.getenv("COMLINK_SECRET_KEY")\n',
        'key = os.environ.get("MY_ACCESS_KEY")\n',
        '# key = os.environ["ACCESS_KEY"]\n',
        'name = "ACCESS_KEY"\n',
    ],
    ids=["namespaced-access", "namespaced-secret", "other-prefix", "comment", "bare-string"],
)
def test_legacy_environment_variable_negatives(tmp_path: Path, source: str) -> None:
    assert "DEP060" not in finding_ids(tmp_path, source)
