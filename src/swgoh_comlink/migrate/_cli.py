# coding=utf-8
"""Command line interface of the migration checker.

Usage::

    python -m swgoh_comlink.migrate [path] [--no-color] [--severity=WARNING] [--fail-on=WARNING]
    swgoh-migrate [path] [--format=json] [--ignore=DEP012,DEP030] [--list-rules]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from ._reporter import format_findings, format_findings_json, format_rules
from ._rules import RULES, SEVERITIES
from ._scanner import ScanStats, scan_directory, scan_file

_SEVERITY_ORDER = {name: rank for rank, name in enumerate(SEVERITIES)}

_EPILOG = """\
exit status:
  0  no reported finding is at or above the --fail-on severity (or --list-rules was given)
  1  a reported finding is at or above the --fail-on severity, or the path does not exist
  2  the command line is invalid

Findings hidden by --severity or --ignore never fail the run. To silence a rule for one statement, add a
comment such as '# swgoh-migrate: ignore[DEP012]' to any of its lines (separate several ids with commas).
"""


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="swgoh_comlink.migrate",
        description="Check Python code for swgoh_comlink migration issues.",
        epilog=_EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="File or directory to scan (default: current directory).",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable colored output.",
    )
    parser.add_argument(
        "--severity",
        choices=["ERROR", "WARNING", "INFO"],
        default="INFO",
        help="Minimum severity level to report (default: INFO).",
    )
    parser.add_argument(
        "--exclude",
        nargs="*",
        default=None,
        help="Additional directory names to exclude from scanning.",
    )
    parser.add_argument(
        "--fail-on",
        choices=["ERROR", "WARNING", "INFO"],
        default="ERROR",
        help="Exit with status 1 when a reported finding has this severity or a higher one (default: ERROR).",
    )
    parser.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        help="Output format (default: text). json prints only a JSON array of findings on stdout.",
    )
    parser.add_argument(
        "--ignore",
        action="append",
        default=[],
        metavar="RULE[,RULE...]",
        help="Rule ids to skip, comma separated. May be given more than once.",
    )
    parser.add_argument(
        "--list-rules",
        action="store_true",
        help="List every rule id with its severity and summary, then exit.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the migration checker and return an exit code."""
    args = _parser().parse_args(argv)
    as_json = args.format == "json"

    if args.list_rules:
        print(format_rules(RULES, as_json=as_json))
        return 0

    ignore = {rule_id for value in args.ignore for part in value.split(",") if (rule_id := part.strip())}
    if unknown := sorted(ignore - {rule.id for rule in RULES}):
        print(f"Warning: unknown rule id(s) in --ignore: {', '.join(unknown)}", file=sys.stderr)

    target = Path(args.path)
    stats = ScanStats()
    if target.is_file():
        findings = scan_file(target, ignore=ignore, stats=stats)
    elif target.is_dir():
        findings = scan_directory(target, exclude_patterns=args.exclude, ignore=ignore, stats=stats)
    else:
        print(f"Error: '{target}' is not a valid file or directory.", file=sys.stderr)
        return 1

    # Filter by minimum severity
    min_severity = _SEVERITY_ORDER[args.severity]
    findings = [f for f in findings if _SEVERITY_ORDER[f.rule.severity] >= min_severity]

    print(format_findings_json(findings) if as_json else format_findings(findings, use_color=not args.no_color))
    if stats.fallback:
        print(
            f"Note: {len(stats.fallback)} file(s) could not be tokenised and were checked line by line, so "
            f"comments and strings in them may be reported: {', '.join(stats.fallback)}",
            file=sys.stderr,
        )
    if stats.unreadable:
        print(
            f"Note: {len(stats.unreadable)} file(s) could not be read and were skipped: {', '.join(stats.unreadable)}",
            file=sys.stderr,
        )

    fail_on = _SEVERITY_ORDER[args.fail_on]
    return 1 if any(_SEVERITY_ORDER[f.rule.severity] >= fail_on for f in findings) else 0
