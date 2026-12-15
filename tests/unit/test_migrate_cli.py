"""swgoh-migrate on the command line: entry points, exit codes, options, and the text and JSON reports."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from importlib.metadata import entry_points
from pathlib import Path
from typing import Any

import pytest

from swgoh_comlink.migrate import main
from swgoh_comlink.migrate._reporter import JSON_FIELDS, format_findings
from swgoh_comlink.migrate._rules import RULES, SEVERITIES
from swgoh_comlink.migrate._scanner import scan_file

# DEP010 applies only to files that import swgoh_comlink.
USES_COMLINK = "import swgoh_comlink\n"
ERROR_LINE = "x = Constants.UnitDefinitions  # needs USES_COMLINK in the file\n"
WARNING_LINE = "import requests\n"
INFO_LINE = "from swgoh_comlink.globals import get_logger\n"


# ── Entry points ────────────────────────────────────────────────────────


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
    """The other tests call the package's ``main``; this shows ``__main__`` runs the same function."""
    from swgoh_comlink.migrate.__main__ import main as dunder_main

    assert dunder_main is main


# ── Exit codes ──────────────────────────────────────────────────────────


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


def test_invalid_path(tmp_path: Path) -> None:
    assert main([str(tmp_path / "nonexistent")]) == 1


def test_help_documents_the_exit_codes(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exited:
        main(["--help"])
    assert exited.value.code == 0
    out = capsys.readouterr().out
    assert "exit status:" in out
    assert "--fail-on" in out
    assert "swgoh-migrate: ignore[DEP012]" in out


# ── Options ─────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("severity", "reported"),
    [("INFO", True), ("WARNING", False), ("ERROR", False)],
)
def test_severity_filter(tmp_path: Path, capsys: pytest.CaptureFixture[str], severity: str, reported: bool) -> None:
    path = tmp_path / "code.py"
    # DEP005 is INFO severity
    path.write_text(INFO_LINE)

    assert main([str(path), "--severity", severity, "--no-color"]) == 0
    out = capsys.readouterr().out
    assert ("DEP005" in out) is reported
    assert ("No migration issues found." in out) is not reported


@pytest.mark.parametrize("no_color", [True, False], ids=["no-color", "color"])
def test_no_color_flag(tmp_path: Path, capsys: pytest.CaptureFixture[str], no_color: bool) -> None:
    path = tmp_path / "code.py"
    path.write_text(WARNING_LINE)

    assert main([str(path), *(["--no-color"] if no_color else [])]) == 0
    out = capsys.readouterr().out
    assert "DEP002" in out
    assert ("\033[" in out) is not no_color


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


# ── The JSON report ─────────────────────────────────────────────────────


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


# ── The text report ─────────────────────────────────────────────────────


def test_format_findings_empty_returns_default_message() -> None:
    assert format_findings([]) == "No migration issues found."


@pytest.mark.parametrize("use_color", [True, False], ids=["color", "no-color"])
def test_format_findings_with_findings(tmp_path: Path, use_color: bool) -> None:
    path = tmp_path / "test.py"
    path.write_text(WARNING_LINE)
    report = format_findings(scan_file(path), use_color=use_color)

    assert "Found 1 migration issue(s) in 1 file(s):" in report
    assert "DEP002" in report
    # Severity is wrapped in yellow ANSI codes only when color is on.
    assert ("[\033[93mWARNING\033[0m]" in report) is use_color
    assert ("\033[" in report) is use_color
    assert ("[WARNING]" in report) is not use_color
