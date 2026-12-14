"""The swgoh-migrate scanner: which files it reads, and how it tells code from comments, strings and signatures."""

from __future__ import annotations

import json
import os
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from swgoh_comlink.migrate import _scanner, main
from swgoh_comlink.migrate._scanner import ScanStats, scan_directory, scan_file
from tests.unit.support import finding_hits, finding_ids, scan_source

WARNING_LINE = "import requests\n"


# ── One file ────────────────────────────────────────────────────────────


def test_clean_file_returns_empty(tmp_path: Path) -> None:
    assert scan_source(tmp_path, "import json\nprint('hello')\n") == []


def test_nonexistent_file_returns_empty(tmp_path: Path) -> None:
    assert scan_file(tmp_path / "does_not_exist.py") == []


def test_finding_has_correct_line_info(tmp_path: Path) -> None:
    findings = scan_source(tmp_path, "# line 1\nimport requests\n# line 3\n")
    match = [x for x in findings if x.rule.id == "DEP002"]
    assert len(match) == 1
    assert match[0].line_number == 2
    assert "import requests" in match[0].line_text


def test_line_text_follows_the_tokenizers_line_count(tmp_path: Path) -> None:
    source = "import os\n\f\nclass A:\n    pass\x1c\u2028\nvalue = Constants.get('UNITS')\n"
    [finding] = scan_source(tmp_path, source)
    assert (finding.line_number, finding.rule.id, finding.line_text) == (5, "DEP012", "value = Constants.get('UNITS')")


def test_one_finding_per_rule_and_line(tmp_path: Path) -> None:
    assert finding_hits(tmp_path, "a, b = Constants.get('x'), Constants.get('y')\n") == [(1, "DEP012")]


# ── A directory: recursion and excludes ─────────────────────────────────


def test_recursive_scan(tmp_path: Path) -> None:
    sub = tmp_path / "pkg"
    sub.mkdir()
    (sub / "module.py").write_text(WARNING_LINE)
    (tmp_path / "top.py").write_text(WARNING_LINE)

    findings = scan_directory(tmp_path)
    files = {f.file for f in findings}
    assert len(files) == 2


@pytest.mark.parametrize(
    ("rel_path", "exclude_patterns"),
    [
        (".venv/b.py", ["vendor"]),
        ("pkg.egg-info/c.py", None),
        ("src/vendor/d.py", ["vend*"]),
        ("old.py", ["old.py"]),
    ],
    ids=["extra-exclude-keeps-defaults", "egg-info-glob", "user-glob", "file-name"],
)
def test_skips_excluded_paths(tmp_path: Path, rel_path: str, exclude_patterns: list[str] | None) -> None:
    skipped = tmp_path / rel_path
    skipped.parent.mkdir(parents=True, exist_ok=True)
    skipped.write_text(WARNING_LINE)
    (tmp_path / "main.py").write_text(WARNING_LINE)

    findings = scan_directory(tmp_path, exclude_patterns=exclude_patterns)
    assert {f.file for f in findings} == {str(tmp_path / "main.py")}


def test_excluded_name_above_the_root_is_ignored(tmp_path: Path) -> None:
    project = tmp_path / "build" / "proj"
    project.mkdir(parents=True)
    (project / "a.py").write_text(WARNING_LINE)

    findings = scan_directory(project)
    assert {f.file for f in findings} == {str(project / "a.py")}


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


# ── Files that cannot be tokenised or read ──────────────────────────────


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


# ── Inline ignore comments ──────────────────────────────────────────────


def test_inline_ignore_comment_suppresses_the_named_rules_on_its_line(tmp_path: Path) -> None:
    source = (
        "x = Constants.get('UNITS')  # swgoh-migrate: ignore[DEP012]\n"
        "y = Constants.get('UNITS')\n"
        "import requests  # swgoh-migrate: ignore[DEP001, DEP002]\n"
        "z = Constants.Segment1.get(1)  # swgoh-migrate: ignore[DEP012]\n"
    )
    assert finding_hits(tmp_path, source) == [(2, "DEP012"), (4, "DEP011")]


def test_inline_ignore_comment_works_in_fallback_mode(tmp_path: Path) -> None:
    source = "import requests  # swgoh-migrate: ignore[DEP002]\nx = '''unterminated\n"
    assert finding_hits(tmp_path, source) == []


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
    assert finding_hits(tmp_path, source) == []


def test_an_ignore_comment_does_not_reach_the_next_statement(tmp_path: Path) -> None:
    source = (
        "x = comlink.get_guild(\n    'g',\n)  # swgoh-migrate: ignore[DEP051]\ny = comlink.get_guild(includeRecent=1)\n"
    )
    assert finding_hits(tmp_path, source) == [(4, "DEP051")]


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
    assert finding_hits(tmp_path, source) == []


def test_parenthesised_multi_line_import_is_found(tmp_path: Path) -> None:
    source = "import os\nfrom swgoh_comlink.helpers import (\n    DataItems,\n    Constants,\n)\n"
    findings = scan_source(tmp_path, source)
    assert [(f.line_number, f.rule.id, f.line_text) for f in findings] == [
        (2, "DEP001", "from swgoh_comlink.helpers import (")
    ]


def test_a_match_on_a_continuation_line_is_reported_on_that_line(tmp_path: Path) -> None:
    source = 'guild = comlink.get_guild(\n    "g",\n    includeRecent=True,\n)\n'
    assert finding_hits(tmp_path, source) == [(3, "DEP051")]


def test_a_string_rule_matches_code_after_a_multi_line_string_but_not_prose_inside_it(tmp_path: Path) -> None:
    source = 'text = """\nfirst\nos.getenv("ACCESS_KEY")\n"""\nvalue = os.environ.get(\n    """SECRET_KEY"""\n)\n'
    assert finding_hits(tmp_path, source) == [(5, "DEP060")]


def test_f_string_text_is_a_string(tmp_path: Path) -> None:
    assert finding_hits(tmp_path, 'msg = f"call getPlayer() via client.getPlayer({1})"\n') == []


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
    assert finding_hits(tmp_path, source) == []


# ── Parameter lists of def and lambda (the keyword rule skips them) ─────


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
    assert "DEP051" not in finding_ids(tmp_path, source)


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
    findings = [f for f in scan_source(tmp_path, source) if f.rule.id == "DEP051"]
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
    assert "DEP051" in finding_ids(tmp_path, source)
