"""swgoh-migrate in v2.10: CI exit codes, JSON output, ignores, accurate scanning and the v3 removal rules."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from collections.abc import Iterator
from importlib.metadata import entry_points
from pathlib import Path
from typing import Any

import pytest

from swgoh_comlink.helpers import Constants, DataItems
from swgoh_comlink.helpers._constants import _LEGACY_NAME_MAP
from swgoh_comlink.migrate import _scanner, main
from swgoh_comlink.migrate._reporter import JSON_FIELDS
from swgoh_comlink.migrate._rules import CAMEL_CASE_METHODS, RULES, SEVERITIES
from swgoh_comlink.migrate._scanner import Finding, ScanStats, scan_directory, scan_file

# DEP010 applies only to files that import swgoh_comlink.
USES_COMLINK = "import swgoh_comlink\n"
ERROR_LINE = "x = Constants.UnitDefinitions  # needs USES_COMLINK in the file\n"
WARNING_LINE = "import requests\n"
INFO_LINE = "from swgoh_comlink.globals import get_logger\n"


def _scan(tmp_path: Path, source: str) -> list[Finding]:
    path = tmp_path / "code.py"
    path.write_text(source, encoding="utf-8")
    return scan_file(path)


def _hits(tmp_path: Path, source: str) -> list[tuple[int, str]]:
    """``(line, rule id)`` of every finding in *source*."""
    return [(f.line_number, f.rule.id) for f in _scan(tmp_path, source)]


def _ids(tmp_path: Path, source: str) -> set[str]:
    return {f.rule.id for f in _scan(tmp_path, source)}


# ── Command line ────────────────────────────────────────────────────────


def test_python_m_runs_without_a_runtime_warning(tmp_path: Path) -> None:
    (tmp_path / "code.py").write_text(WARNING_LINE)
    completed = subprocess.run(
        [sys.executable, "-W", "error", "-m", "swgoh_comlink.migrate", str(tmp_path), "--no-color"],
        capture_output=True,
        text=True,
        env={**os.environ, "PYTHONWARNINGS": "error"},
    )
    assert completed.returncode == 0, completed.stderr
    assert completed.stderr == ""
    assert "DEP002" in completed.stdout


def test_console_script_entry_point_is_main() -> None:
    [script] = [ep for ep in entry_points(group="console_scripts") if ep.name == "swgoh-migrate"]
    assert script.value == "swgoh_comlink.migrate:main"
    assert script.load() is main


def test_main_is_importable_from_the_dunder_main_module() -> None:
    from swgoh_comlink.migrate.__main__ import main as dunder_main

    assert dunder_main is main


@pytest.mark.parametrize(
    ("source", "fail_on", "exit_code"),
    [
        (USES_COMLINK + ERROR_LINE, None, 1),
        (WARNING_LINE, None, 0),
        (INFO_LINE, None, 0),
        (USES_COMLINK + ERROR_LINE, "ERROR", 1),
        (WARNING_LINE, "ERROR", 0),
        (INFO_LINE, "ERROR", 0),
        (USES_COMLINK + ERROR_LINE, "WARNING", 1),
        (WARNING_LINE, "WARNING", 1),
        (INFO_LINE, "WARNING", 0),
        (USES_COMLINK + ERROR_LINE, "INFO", 1),
        (WARNING_LINE, "INFO", 1),
        (INFO_LINE, "INFO", 1),
        ("print('clean')\n", "INFO", 0),
    ],
)
def test_fail_on_sets_the_exit_code(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], source: str, fail_on: str | None, exit_code: int
) -> None:
    path = tmp_path / "code.py"
    path.write_text(source)
    assert main([str(path), "--no-color", *(["--fail-on", fail_on] if fail_on else [])]) == exit_code


def test_findings_hidden_by_severity_do_not_fail_the_run(tmp_path: Path) -> None:
    path = tmp_path / "code.py"
    path.write_text(WARNING_LINE)
    assert main([str(path), "--severity", "ERROR", "--fail-on", "WARNING"]) == 0


def test_help_documents_the_exit_codes(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exited:
        main(["--help"])
    assert exited.value.code == 0
    out = capsys.readouterr().out
    assert "exit status:" in out
    assert "--fail-on" in out
    assert "swgoh-migrate: ignore[DEP012]" in out


def test_json_output_is_only_a_list_of_findings(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = tmp_path / "code.py"
    path.write_text(WARNING_LINE + USES_COMLINK + ERROR_LINE)
    assert main([str(path), "--format", "json"]) == 1
    captured = capsys.readouterr()
    records: list[dict[str, Any]] = json.loads(captured.out)
    assert captured.err == ""
    assert [tuple(record) for record in records] == [JSON_FIELDS] * 2
    assert records[0] == {
        "file": str(path),
        "line": 1,
        "rule_id": "DEP002",
        "severity": "WARNING",
        "message": "Import of 'requests' library detected.",
        "suggestion": next(rule.suggestion for rule in RULES if rule.id == "DEP002"),
        "line_text": "import requests",
    }
    assert (records[1]["line"], records[1]["rule_id"], records[1]["severity"]) == (3, "DEP010", "ERROR")


def test_json_output_with_no_findings_is_an_empty_list(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = tmp_path / "code.py"
    path.write_text("print('clean')\n")
    assert main([str(path), "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out) == []


def test_ignore_is_repeatable_and_comma_separated(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = tmp_path / "code.py"
    path.write_text(WARNING_LINE + USES_COMLINK + ERROR_LINE + INFO_LINE)
    assert main([str(path), "--format", "json", "--ignore", "DEP010,DEP005", "--ignore", "DEP002"]) == 0
    assert json.loads(capsys.readouterr().out) == []


def test_ignore_warns_about_an_unknown_rule_id(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = tmp_path / "code.py"
    path.write_text(WARNING_LINE)
    assert main([str(path), "--ignore", "DEP999"]) == 0
    assert "DEP999" in capsys.readouterr().err


def test_list_rules(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--list-rules"]) == 0
    lines = capsys.readouterr().out.splitlines()
    ids = [line.split()[0] for line in lines]
    assert ids == list(dict.fromkeys(rule.id for rule in RULES))
    assert "DEP010  ERROR    Constants.<legacy collection name> raises AttributeError." in lines
    assert all(line.split()[1] in SEVERITIES for line in lines)


def test_list_rules_as_json(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--list-rules", "--format", "json"]) == 0
    rows = json.loads(capsys.readouterr().out)
    assert {row["rule_id"] for row in rows} == {rule.id for rule in RULES}
    assert all(set(row) == {"rule_id", "severity", "summary"} for row in rows)


# ── Inline ignore comments ──────────────────────────────────────────────


def test_inline_ignore_comment_suppresses_the_named_rules_on_its_line(tmp_path: Path) -> None:
    source = (
        "x = Constants.get('UNITS')  # swgoh-migrate: ignore[DEP012]\n"
        "y = Constants.get('UNITS')\n"
        "import requests  # swgoh-migrate: ignore[DEP001, DEP002]\n"
        "z = Constants.Segment1.get(1)  # swgoh-migrate: ignore[DEP012]\n"
    )
    assert _hits(tmp_path, source) == [(2, "DEP012"), (4, "DEP011")]


def test_inline_ignore_comment_works_in_fallback_mode(tmp_path: Path) -> None:
    source = "import requests  # swgoh-migrate: ignore[DEP002]\nx = '''unterminated\n"
    assert _hits(tmp_path, source) == []


# ── Accuracy: comments, strings and multi-line statements ───────────────


@pytest.mark.parametrize(
    "source",
    [
        "# use Constants.get( to resolve a name\n",
        "x = 1  # Constants.get(\n",
        'text = "from swgoh_comlink.helpers import Constants"\n',
        '"""\nfrom swgoh_comlink.helpers import Constants\nimport requests\n"""\n',
        "doc = 'call client.getPlayer(1) or Constants.UnitDefinitions'\n",
        "# comlink = SwgohComlink()\n",
    ],
    ids=["comment", "trailing-comment", "string", "docstring", "string-with-code", "commented-out-code"],
)
def test_code_rules_ignore_comments_and_strings(tmp_path: Path, source: str) -> None:
    assert _hits(tmp_path, source) == []


def test_parenthesised_multi_line_import_is_found(tmp_path: Path) -> None:
    source = "import os\nfrom swgoh_comlink.helpers import (\n    DataItems,\n    Constants,\n)\n"
    findings = _scan(tmp_path, source)
    assert [(f.line_number, f.rule.id, f.line_text) for f in findings] == [
        (2, "DEP001", "from swgoh_comlink.helpers import (")
    ]


def test_a_match_on_a_continuation_line_is_reported_on_that_line(tmp_path: Path) -> None:
    source = 'guild = comlink.get_guild(\n    "g",\n    includeRecent=True,\n)\n'
    assert _hits(tmp_path, source) == [(3, "DEP051")]


def test_one_finding_per_rule_and_line(tmp_path: Path) -> None:
    assert _hits(tmp_path, "a, b = Constants.get('x'), Constants.get('y')\n") == [(1, "DEP012")]


def test_a_string_rule_matches_code_after_a_multi_line_string_but_not_prose_inside_it(tmp_path: Path) -> None:
    source = 'text = """\nfirst\nos.getenv("ACCESS_KEY")\n"""\nvalue = os.environ.get(\n    """SECRET_KEY"""\n)\n'
    assert _hits(tmp_path, source) == [(5, "DEP060")]


def test_f_string_text_is_a_string(tmp_path: Path) -> None:
    assert _hits(tmp_path, 'msg = f"call getPlayer() via client.getPlayer({1})"\n') == []


def test_a_file_that_cannot_be_tokenised_is_scanned_line_by_line_and_counted(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "broken.py").write_text("import requests\nx = '''never closed\n# Constants.get(\n")
    (tmp_path / "good.py").write_text("print('ok')\n")
    stats = ScanStats()
    findings = scan_directory(tmp_path, stats=stats)
    assert [(f.line_number, f.rule.id) for f in findings] == [(1, "DEP002"), (3, "DEP012")]
    assert (stats.scanned, stats.fallback, stats.unreadable) == (2, [str(tmp_path / "broken.py")], [])
    assert main([str(tmp_path), "--no-color"]) == 0
    assert "1 file(s) could not be tokenised" in capsys.readouterr().err


def test_an_unreadable_file_is_counted(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / "latin1.py").write_bytes(b"name = '\xe9'\n")
    stats = ScanStats()
    assert scan_directory(tmp_path, stats=stats) == []
    assert (stats.scanned, stats.unreadable) == (0, [str(tmp_path / "latin1.py")])
    assert main([str(tmp_path), "--format", "json"]) == 0
    captured = capsys.readouterr()
    assert json.loads(captured.out) == []
    assert "1 file(s) could not be read and were skipped" in captured.err


# ── DEP010 / DEP012: legacy Constants names ─────────────────────────────


@pytest.mark.parametrize("name", sorted(set(_LEGACY_NAME_MAP) - {"None"}))
def test_every_legacy_name_is_an_error_as_an_attribute(tmp_path: Path, name: str) -> None:
    with pytest.raises(AttributeError):
        getattr(Constants, name)
    [finding] = _scan(tmp_path, f"{USES_COMLINK}value = Constants.{name}\n")
    assert (finding.rule.id, finding.rule.severity) == ("DEP010", "ERROR")
    assert "AttributeError" in finding.rule.message
    member = _LEGACY_NAME_MAP[name]
    assert f"DataItems.{member}" in finding.rule.suggestion
    assert DataItems[member] is not None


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


@pytest.mark.parametrize("name", V29_DEP010_NAMES)
def test_every_name_the_v29_rule_covered_is_still_an_error(tmp_path: Path, name: str) -> None:
    with pytest.raises(AttributeError):
        getattr(Constants, name)
    assert _hits(tmp_path, f"{USES_COMLINK}value = Constants.{name}\n") == [(2, "DEP010")]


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
    assert ("DEP010" in _ids(tmp_path, USES_COMLINK + line)) is found


@pytest.mark.parametrize("name", ["UnitDefinitions", "AccountLinking", "EraDefinitions"])
def test_constants_get_with_a_legacy_name_stays_informational(tmp_path: Path, name: str) -> None:
    assert Constants.get(name) is not None
    assert _hits(tmp_path, f'value = Constants.get("{name}")\n') == [(1, "DEP012")]


def test_dep010_does_not_match_a_longer_or_current_name(tmp_path: Path) -> None:
    source = f"{USES_COMLINK}a = Constants.UnitDefinitionsX\nb = Constants.Segment1\nc = DataItems.UNITS\n"
    assert _ids(tmp_path, source) == {"DEP011"}


# ── DEP050: camelCase method aliases ────────────────────────────────────


@pytest.mark.parametrize(("alias", "target"), sorted(CAMEL_CASE_METHODS.items()))
def test_each_camel_case_alias_call_is_flagged_with_its_replacement(tmp_path: Path, alias: str, target: str) -> None:
    [finding] = _scan(tmp_path, f"result = comlink.{alias}(1)\n")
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
    assert "DEP050" not in _ids(tmp_path, source)


def test_a_longer_alias_is_not_reported_as_its_prefix(tmp_path: Path) -> None:
    [finding] = _scan(tmp_path, "comlink.getPlayerArena(1)\n")
    assert finding.rule.message.startswith("getPlayerArena()")


def test_an_unrelated_object_with_a_camel_case_method_is_flagged(tmp_path: Path) -> None:
    """Known false positive: the scanner cannot tell which object a method belongs to."""
    assert _ids(tmp_path, "score = game_api.getPlayer(42)\n") == {"DEP050"}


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
    [finding] = _scan(tmp_path, source)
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
    assert "DEP051" not in _ids(tmp_path, source)


def test_two_deprecated_spellings_on_one_line_give_two_findings(tmp_path: Path) -> None:
    assert _ids(tmp_path, "comlink.getPlayerArena(allycode=1, playerDetailsOnly=True)\n") == {"DEP050", "DEP051"}


# ── DEP052: get_name_spaces ─────────────────────────────────────────────


def test_get_name_spaces_is_flagged(tmp_path: Path) -> None:
    [finding] = _scan(tmp_path, "spaces = comlink.get_name_spaces(only_compatible=True)\n")
    assert (finding.rule.id, finding.rule.severity) == ("DEP052", "WARNING")
    assert "Remove the call" in finding.rule.suggestion


@pytest.mark.parametrize("source", ["def get_name_spaces(self):\n    pass\n", "# comlink.get_name_spaces()\n"])
def test_get_name_spaces_negatives(tmp_path: Path, source: str) -> None:
    assert "DEP052" not in _ids(tmp_path, source)


# ── DEP060: legacy environment variable names ──────────────────────────


@pytest.mark.parametrize("name", ["ACCESS_KEY", "SECRET_KEY"])
@pytest.mark.parametrize(
    "template",
    [
        'key = os.environ["{name}"]\n',
        "key = os.environ['{name}']\n",
        'key = os.environ.get("{name}")\n',
        'key = os.environ.get("{name}", "")\n',
        'key = os.getenv("{name}")\n',
        'key = environ[ "{name}" ]\n',
    ],
)
def test_legacy_environment_variable_reads_are_flagged(tmp_path: Path, template: str, name: str) -> None:
    [finding] = _scan(tmp_path, template.format(name=name))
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
    assert "DEP060" not in _ids(tmp_path, source)


# ── Severities and ids of the rules that existed before v2.10 ───────────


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


def test_import_of_constants_among_several_names_is_found(tmp_path: Path) -> None:
    assert _ids(tmp_path, "from swgoh_comlink.helpers import DataItems, Constants\n") == {"DEP001"}


# ── Performance: pruning and compiling once ─────────────────────────────


@pytest.fixture
def walked(monkeypatch: pytest.MonkeyPatch) -> Iterator[list[str]]:
    roots: list[str] = []
    real_walk = os.walk

    def recording_walk(top: Any, *args: Any, **kwargs: Any) -> Iterator[tuple[str, list[str], list[str]]]:
        for root, dirs, files in real_walk(top, *args, **kwargs):
            roots.append(root)
            yield root, dirs, files

    monkeypatch.setattr(_scanner.os, "walk", recording_walk)
    yield roots


def test_excluded_directories_are_never_entered(tmp_path: Path, walked: list[str]) -> None:
    for name in (".venv/lib/site", "node_modules/pkg", ".git/objects", "vendor/x", "src/pkg"):
        (tmp_path / name).mkdir(parents=True)
        (tmp_path / name / "m.py").write_text(WARNING_LINE)
    findings = scan_directory(tmp_path, exclude_patterns=["vendor"])
    assert {f.file for f in findings} == {str(tmp_path / "src" / "pkg" / "m.py")}
    entered = {Path(root).relative_to(tmp_path).as_posix() for root in walked}
    assert entered == {".", "src", "src/pkg"}


def test_rules_are_compiled_once(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / "code.py"
    path.write_text(WARNING_LINE + "import json\nx = os.getenv('ACCESS_KEY')\n")
    first = scan_file(path)

    def no_compile(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("a rule was compiled again")

    monkeypatch.setattr(_scanner.re, "compile", no_compile)
    assert [(f.line_number, f.rule) for f in scan_file(path)] == [(f.line_number, f.rule) for f in first]


# ── Line text, statement-wide ignores, signatures, docstrings and DEP004 ─


def test_line_text_follows_the_tokenizers_line_count(tmp_path: Path) -> None:
    source = "import os\n\f\nclass A:\n    pass\x1c\u2028\nvalue = Constants.get('UNITS')\n"
    [finding] = _scan(tmp_path, source)
    assert (finding.line_number, finding.rule.id, finding.line_text) == (5, "DEP012", "value = Constants.get('UNITS')")


@pytest.mark.parametrize(
    "source",
    [
        "x = comlink.get_guild(\n    'g',\n    includeRecent=True,\n)  # swgoh-migrate: ignore[DEP051]\n",
        "x = comlink.get_guild(  # swgoh-migrate: ignore[DEP051]\n    'g',\n    includeRecent=True,\n)\n",
        "x = comlink.get_guild(\n    'g',\n    # swgoh-migrate: ignore[DEP051]\n    includeRecent=True,\n)\n",
    ],
    ids=["after-closing-bracket", "first-line", "own-line-inside"],
)
def test_an_ignore_comment_on_any_line_of_a_statement_applies_to_all_of_it(tmp_path: Path, source: str) -> None:
    assert _hits(tmp_path, source) == []


def test_an_ignore_comment_does_not_reach_the_next_statement(tmp_path: Path) -> None:
    source = (
        "x = comlink.get_guild(\n    'g',\n)  # swgoh-migrate: ignore[DEP051]\ny = comlink.get_guild(includeRecent=1)\n"
    )
    assert _hits(tmp_path, source) == [(4, "DEP051")]


@pytest.mark.parametrize(
    "source",
    [
        "def get_arena(self, playerDetailsOnly=False):\n    pass\n",
        "async def get_guild(\n    self,\n    includeRecent: bool = False,\n) -> None:\n    pass\n",
        "handler = lambda a, includeRecent=True: a\n",
        "handler = lambda a, b=(1, 2), includeRecent=True: a\n",
    ],
    ids=["def", "async-def-multi-line", "lambda", "lambda-with-tuple-default"],
)
def test_keyword_rule_ignores_parameters_of_definitions(tmp_path: Path, source: str) -> None:
    assert "DEP051" not in _ids(tmp_path, source)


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
    assert _hits(tmp_path, source) == [(2, "DEP010")]


@pytest.mark.parametrize(
    ("source", "lines"),
    [
        ("def f3(a=c.get_player_arena(1, playerDetailsOnly=True)): pass\n", [1]),
        ("def f4(a, b=dict(includeRecent=1), *, k=2): pass\n", [1]),
        ("def f5(\n    a,\n    playerDetailsOnly=False,\n    b=h(includeRecent=2),\n):\n    pass\n", [4]),
        ("async def f6(a=g(x, includeRecent=1)): pass\n", [1]),
        ("f7 = lambda a=g(includeRecent=1): a\n", [1]),
        ("f8 = lambda playerDetailsOnly=1, b=g(includeRecent=1): b\n", [1]),
        ("def f9(a=lambda includeRecent=1: g(playerDetailsOnly=2)): pass\n", [1]),
        ("def f10(a=lambda includeRecent=1: 0, b=[x for x in g(includeRecent=2)]): pass\n", [1]),
        ("def f11(a=lambda b=lambda includeRecent=1: 0: 0): pass\n", []),
    ],
    ids=[
        "call-in-default",
        "dict-call-in-default",
        "multi-line",
        "async-def",
        "lambda-default-call",
        "lambda-param-and-call",
        "lambda-in-def-default",
        "nested-brackets",
        "nested-lambdas",
    ],
)
def test_keyword_rule_finds_calls_inside_default_values(tmp_path: Path, source: str, lines: list[int]) -> None:
    findings = [f for f in _scan(tmp_path, source) if f.rule.id == "DEP051"]
    assert [f.line_number for f in findings] == lines


@pytest.mark.parametrize(
    "source",
    [
        "def fetch(self):\n    return self.get_guild('g', includeRecent=True)\n",
        "fetch = lambda c: c.get_guild('g', includeRecent=True)\n",
        "def fetch(self, flag=None): return self.get_guild('g', includeRecent=True)\n",
    ],
    ids=["call-in-body", "call-in-lambda-body", "call-after-one-line-def"],
)
def test_keyword_rule_still_finds_calls_in_function_bodies(tmp_path: Path, source: str) -> None:
    assert "DEP051" in _ids(tmp_path, source)


@pytest.mark.parametrize(
    "source",
    [
        'def setup():\n    """Read os.environ["ACCESS_KEY"] first."""\n',
        "help_text = 'use os.getenv(\"SECRET_KEY\") to read it'\n",
        "logging.info('call logging.getLogger(\"httpx\") to configure it')\n",
    ],
    ids=["docstring", "prose-string", "logger-rule-in-prose"],
)
def test_string_rules_ignore_code_quoted_inside_a_string(tmp_path: Path, source: str) -> None:
    assert _hits(tmp_path, source) == []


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
    assert ("DEP004" in _ids(tmp_path, source)) is found


def test_dep004_pattern_has_no_unbounded_wildcard() -> None:
    [rule] = [rule for rule in RULES if rule.id == "DEP004"]
    assert ".+" not in rule.pattern
    assert ".*" not in rule.pattern
