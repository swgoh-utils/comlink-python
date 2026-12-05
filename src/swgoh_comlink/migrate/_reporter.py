# coding=utf-8
"""Format scan results for console output."""

from __future__ import annotations

import json
from collections.abc import Iterable

from ._rules import MigrationRule
from ._scanner import Finding

#: The fields of each finding in ``--format json``, in order.
JSON_FIELDS = ("file", "line", "rule_id", "severity", "message", "suggestion", "line_text")

# ANSI color codes
_COLORS = {
    "ERROR": "\033[91m",
    "WARNING": "\033[93m",
    "INFO": "\033[94m",
    "RESET": "\033[0m",
    "BOLD": "\033[1m",
    "DIM": "\033[2m",
}


def format_findings(findings: list[Finding], *, use_color: bool = True) -> str:
    """Format findings as a human-readable report."""
    if not findings:
        return "No migration issues found."

    lines: list[str] = []

    # Group by file
    grouped: dict[str, list[Finding]] = {}
    for f in findings:
        grouped.setdefault(f.file, []).append(f)

    # Count by severity
    counts = {"ERROR": 0, "WARNING": 0, "INFO": 0}
    for f in findings:
        counts[f.rule.severity] += 1

    # Summary header
    lines.append(f"Found {len(findings)} migration issue(s) in {len(grouped)} file(s):")
    lines.append(f"  {counts['ERROR']} error(s), {counts['WARNING']} warning(s), {counts['INFO']} info")
    lines.append("")

    for file_path, file_findings in sorted(grouped.items()):
        lines.append(f"--- {file_path} ---")
        for f in sorted(file_findings, key=lambda x: x.line_number):
            sev = f.rule.severity
            if use_color:
                sev_str = f"{_COLORS[sev]}{sev}{_COLORS['RESET']}"
            else:
                sev_str = sev
            lines.append(f"  Line {f.line_number}: [{sev_str}] {f.rule.id}: {f.rule.message}")
            lines.append(f"    {f.line_text}")
            lines.append(f"    -> {f.rule.suggestion}")
            lines.append("")

    return "\n".join(lines)


def _ordered(findings: list[Finding]) -> list[Finding]:
    """*findings* in report order: by file, then line; the scanner's rule order within a line."""
    return sorted(findings, key=lambda f: (f.file, f.line_number))


def format_findings_json(findings: list[Finding]) -> str:
    """Format findings as a JSON array of objects with the keys in :data:`JSON_FIELDS`."""
    records = [
        dict(
            zip(
                JSON_FIELDS,
                (f.file, f.line_number, f.rule.id, f.rule.severity, f.rule.message, f.rule.suggestion, f.line_text),
                strict=True,
            )
        )
        for f in _ordered(findings)
    ]
    return json.dumps(records, indent=2)


def rule_summaries(rules: Iterable[MigrationRule]) -> list[tuple[str, str, str]]:
    """``(id, severity, summary)`` of each rule id, once per id, in rule order."""
    seen: dict[str, tuple[str, str, str]] = {}
    for rule in rules:
        seen.setdefault(rule.id, (rule.id, rule.severity, rule.summary or rule.message))
    return list(seen.values())


def format_rules(rules: Iterable[MigrationRule], *, as_json: bool = False) -> str:
    """List the rule ids with their severity and summary, as text columns or as a JSON array."""
    summaries = rule_summaries(rules)
    if as_json:
        return json.dumps(
            [dict(zip(("rule_id", "severity", "summary"), row, strict=True)) for row in summaries], indent=2
        )
    return "\n".join(f"{rule_id}  {severity:<7}  {summary}" for rule_id, severity, summary in summaries)
