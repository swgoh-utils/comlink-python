# coding=utf-8
"""Scan Python files for deprecated swgoh_comlink patterns."""

from __future__ import annotations

import fnmatch
import functools
import io
import os
import re
import tokenize
from bisect import bisect_right
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from operator import itemgetter
from pathlib import Path

from ._rules import RULES, MigrationRule


@dataclass
class Finding:
    """A single migration issue found in a file."""

    file: str
    line_number: int
    line_text: str
    rule: MigrationRule


@dataclass
class ScanStats:
    """What a scan did besides finding issues.

    ``fallback`` lists the files that could not be tokenised and were matched line by line, so comments and
    string literals were not told apart from code in them. ``unreadable`` lists the files that could not be read.
    """

    scanned: int = 0
    fallback: list[str] = field(default_factory=list)
    unreadable: list[str] = field(default_factory=list)


_DEFAULT_EXCLUDES = frozenset(
    {
        ".venv",
        "venv",
        "__pycache__",
        ".git",
        "node_modules",
        ".tox",
        ".mypy_cache",
        ".pytest_cache",
        "dist",
        "build",
        ".eggs",
        "*.egg-info",
    }
)

# ``# swgoh-migrate: ignore[DEP012]`` or ``ignore[DEP012, DEP001]`` suppresses those rules on its statement.
_IGNORE_COMMENT = re.compile(r"#\s*swgoh-migrate:\s*ignore\[([\w\s,]+)\]")

# Token types whose text is string content: a whole literal, or the literal parts of an f-string (3.12+) or
# t-string (3.14+), whose replacement fields are tokenised as code.
_STRING_TOKENS = frozenset(
    token
    for token in (
        tokenize.STRING,
        getattr(tokenize, "FSTRING_MIDDLE", None),
        getattr(tokenize, "TSTRING_MIDDLE", None),
    )
    if token is not None
)
_SKIPPED_TOKENS = frozenset({tokenize.NL, tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER, tokenize.COMMENT})


@dataclass(frozen=True)
class _CompiledRule:
    rule: MigrationRule
    pattern: re.Pattern[str]
    requires: re.Pattern[str] | None


@functools.cache
def _compile(rule: MigrationRule) -> _CompiledRule:
    requires = re.compile(rule.requires, re.MULTILINE) if rule.requires is not None else None
    # MULTILINE: the views hold one logical line per line of text, and ``^`` means the start of one.
    return _CompiledRule(rule, re.compile(rule.pattern, re.MULTILINE), requires)


class _Views:
    """A file as the rules see it: its logical lines, one per line of text, in two views.

    A logical line is one statement, with the physical lines of a bracketed or continued statement joined
    by a space and without comments. ``code`` has every string literal replaced by ``""``; ``full`` keeps
    them. Each view records where each token starts and on which physical line, to report a match there.
    ``signatures`` holds the ``code`` spans of the parameter lists of ``def`` and ``lambda``, each with the
    bracket depth of its parameter names, and ``depths`` the bracket depth of each token.
    """

    def __init__(self) -> None:
        self.code_starts: list[int] = []
        self.full_starts: list[int] = []
        self.strings: list[tuple[int, int]] = []  # (start, end) of each string token in the ``full`` view
        self.rows: list[int] = []
        self.depths: list[int] = []
        self.signatures: list[tuple[int, int, int]] = []
        self._code: list[str] = []
        self._full: list[str] = []
        self._code_length = self._full_length = 0
        self.code = self.full = ""

    def append(self, row: int, gap: str, code: str, full: str, is_string: bool, depth: int) -> int:
        """Add a token; return where it starts in the ``code`` view. Called once per token, so kept lean."""
        width = len(gap)
        code_start = self._code_length + width
        full_start = self._full_length + width
        self.code_starts.append(code_start)
        self.full_starts.append(full_start)
        self.rows.append(row)
        self.depths.append(depth)
        self._code += (gap, code)
        self._full += (gap, full)
        self._code_length = code_start + len(code)
        self._full_length = full_start + len(full)
        if is_string:
            self.strings.append((full_start, self._full_length))
        return code_start

    @property
    def code_length(self) -> int:
        return self._code_length

    def finish(self) -> _Views:
        self.code, self.full = "".join(self._code), "".join(self._full)
        return self

    def row_at(self, position: int, in_strings: bool) -> int:
        """The physical line holding character *position* of the ``full`` (or ``code``) view."""
        text, starts = (self.full, self.full_starts) if in_strings else (self.code, self.code_starts)
        index = max(bisect_right(starts, position) - 1, 0)
        # A multi-line string literal keeps its newlines in the full view.
        return self.rows[index] + text.count("\n", starts[index], position)

    def inside_string(self, position: int) -> bool:
        """Whether character *position* of the ``full`` view is inside a string literal."""
        index = bisect_right(self.strings, position, key=itemgetter(0)) - 1
        return index >= 0 and position < self.strings[index][1]

    def in_signature(self, position: int) -> bool:
        """Whether character *position* of the ``code`` view is a parameter of a ``def`` or ``lambda``.

        Only the parameter list itself counts, not a call nested in a default value's own brackets.
        """
        index = bisect_right(self.code_starts, position) - 1
        depth = self.depths[index] if index >= 0 else 0
        return any(start <= position < end and depth == level for start, end, level in self.signatures)


def _physical_lines(text: str) -> list[str]:
    """*text* split into lines as the tokenizer counts them: at ``\\n`` only, not at form feeds and the like."""
    return [line.removesuffix("\r") for line in text.split("\n")]


def _ignore_ids(comment: str) -> set[str]:
    match = _IGNORE_COMMENT.search(comment)
    return {rule_id for part in match.group(1).split(",") if (rule_id := part.strip())} if match else set()


def _tokenise(text: str) -> tuple[_Views, dict[int, set[str]]]:
    """The rules' views of *text*, and the rule ids each physical line ignores.

    An ignore comment on any physical line of a statement applies to every line of that statement.
    Raises ``tokenize.TokenError`` or ``SyntaxError`` when *text* cannot be tokenised.
    """
    views = _Views()
    comments: dict[int, set[str]] = {}
    statements: list[tuple[int, int]] = []  # first and last physical line of each logical line
    previous_end: tuple[int, int] | None = None
    first_row = 0
    gap = ""
    depth = 0
    # Open parameter lists: (closing symbol, code offset where it starts, bracket depth it closes at, bracket depth
    # of its parameter names). A def's list closes at its ")", a lambda's at the ":" at its own depth.
    opened: list[tuple[str, int, int, int]] = []
    two_back = one_back = ""  # the last two code tokens, to see "def name ("
    for kind, string, start, end, _ in tokenize.generate_tokens(io.StringIO(text).readline):
        if kind == tokenize.COMMENT and (ids := _ignore_ids(string)):
            comments.setdefault(start[0], set()).update(ids)
        if kind == tokenize.NEWLINE:
            if previous_end is not None:
                statements.append((first_row, start[0]))
                views.signatures += [(begin, views.code_length, level) for _, begin, _, level in opened]
                gap, previous_end, depth, opened, two_back, one_back = "\n", None, 0, [], "", ""
            continue
        if kind in _SKIPPED_TOKENS:
            continue
        if previous_end is None:
            first_row = start[0]
        elif previous_end[0] == start[0]:
            gap = " " * max(start[1] - previous_end[1], 0)
        else:
            gap = " "
        is_string = kind in _STRING_TOKENS
        code = ('""' if kind == tokenize.STRING else "") if is_string else string
        offset = views.append(start[0], gap, code, string, is_string, depth)
        previous_end, gap = end, ""
        if kind == tokenize.OP:
            if string in "([{":
                if string == "(" and two_back == "def":
                    opened.append((")", offset, depth, depth + 1))
                depth += 1
            elif string in ")]}":
                depth -= 1
            if opened and string == opened[-1][0] and depth == opened[-1][2]:
                _, begin, _, level = opened.pop()
                views.signatures.append((begin, offset + 1, level))
        elif string == "lambda" and kind == tokenize.NAME:
            opened.append((":", offset, depth, depth))
        two_back, one_back = one_back, string
    if previous_end is not None:
        views.signatures += [(begin, views.code_length, level) for _, begin, _, level in opened]
    ignores = dict(comments)
    for first, last in statements:
        if shared := set().union(*(comments.get(row, set()) for row in range(first, last + 1))):
            for row in range(first, last + 1):
                ignores[row] = shared
    return views.finish(), ignores


def _applicable(rules: Iterable[MigrationRule], text: str) -> list[_CompiledRule]:
    """The compiled *rules* whose ``requires`` pattern, if any, matches *text*."""
    compiled = [_compile(rule) for rule in rules]
    return [rule for rule in compiled if rule.requires is None or rule.requires.search(text)]


def _scan_tokens(text: str, rules: Sequence[MigrationRule]) -> list[tuple[int, int]]:
    """``(line number, rule index)`` of every finding in *text*, matching rules against logical lines."""
    views, ignores = _tokenise(text)
    hits: set[tuple[int, int]] = set()
    required: dict[re.Pattern[str], bool] = {}
    for index, compiled in enumerate(_compile(rule) for rule in rules):
        rule = compiled.rule
        if compiled.requires is not None:
            if compiled.requires not in required:
                required[compiled.requires] = compiled.requires.search(views.code) is not None
            if not required[compiled.requires]:
                continue
        at = "at" if "at" in compiled.pattern.groupindex else 0
        for match in compiled.pattern.finditer(views.full if rule.in_strings else views.code):
            position = match.start(at)
            # A rule about string contents still matches only code that holds the string, not prose in one.
            if rule.in_strings and views.inside_string(match.start()):
                continue
            if rule.skip_signatures and views.in_signature(position):
                continue
            row = views.row_at(position, rule.in_strings)
            if rule.id not in ignores.get(row, ()):
                hits.add((row, index))
    return sorted(hits)


def _scan_lines(text: str, rules: Sequence[MigrationRule]) -> list[tuple[int, int]]:
    """``(line number, rule index)`` of every finding in *text*, matching rules against each physical line."""
    indexes = {id(rule): index for index, rule in enumerate(rules)}
    compiled = _applicable(rules, text)
    hits: list[tuple[int, int]] = []
    for line_no, line in enumerate(_physical_lines(text), start=1):
        ignored = _ignore_ids(line)
        hits.extend(
            (line_no, indexes[id(rule.rule)])
            for rule in compiled
            if rule.rule.id not in ignored and rule.pattern.search(line)
        )
    return hits


def scan_file(
    file_path: Path,
    *,
    ignore: Iterable[str] = (),
    stats: ScanStats | None = None,
) -> list[Finding]:
    """Scan a single Python file against all migration rules.

    Rules match code only: comments never, and string literals only for rules with ``in_strings`` set. A file
    that cannot be tokenised is matched line by line instead, and is listed in ``stats.fallback``. A file that
    cannot be read has no findings and is listed in ``stats.unreadable``. Rules whose id is in *ignore* are
    skipped.
    """
    try:
        text = file_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        if stats is not None:
            stats.unreadable.append(str(file_path))
        return []
    if stats is not None:
        stats.scanned += 1

    skipped = frozenset(ignore)
    rules = [rule for rule in RULES if rule.id not in skipped]
    try:
        hits = _scan_tokens(text, rules)
    except (tokenize.TokenError, SyntaxError):
        if stats is not None:
            stats.fallback.append(str(file_path))
        hits = _scan_lines(text, rules)

    physical = _physical_lines(text)
    return [
        Finding(
            file=str(file_path),
            line_number=line_no,
            line_text=physical[line_no - 1].strip() if line_no <= len(physical) else "",
            rule=rules[index],
        )
        for line_no, index in hits
    ]


def _python_files(directory: Path, excludes: frozenset[str]) -> list[Path]:
    """The ``.py`` files below *directory*, never entering a directory whose name matches *excludes*."""

    def excluded(name: str) -> bool:
        return any(fnmatch.fnmatch(name, pattern) for pattern in excludes)

    found: list[Path] = []
    for root, dirs, files in os.walk(directory):
        dirs[:] = [name for name in dirs if not excluded(name)]
        found.extend(Path(root, name) for name in files if name.endswith(".py") and not excluded(name))
    return sorted(found)


def scan_directory(
    directory: Path,
    exclude_patterns: list[str] | None = None,
    *,
    ignore: Iterable[str] = (),
    stats: ScanStats | None = None,
) -> list[Finding]:
    """Recursively scan a directory for Python files.

    A file is skipped when its name, or any directory between ``directory`` and the file, matches a
    default exclude or one of ``exclude_patterns`` (``fnmatch`` patterns, added to the defaults). Excluded
    directories are not entered. *ignore* and *stats* are as for :func:`scan_file`.
    """
    excludes = _DEFAULT_EXCLUDES.union(exclude_patterns or ())
    skipped = frozenset(ignore)
    return [
        finding
        for py_file in _python_files(directory, excludes)
        for finding in scan_file(py_file, ignore=skipped, stats=stats)
    ]
