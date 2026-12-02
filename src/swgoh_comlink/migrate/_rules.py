# coding=utf-8
"""Migration rule definitions for detecting deprecated patterns."""

from __future__ import annotations

import keyword
import re
from dataclasses import dataclass

from ..helpers._constants import _LEGACY_NAME_MAP

#: Severity names, least severe first.
SEVERITIES: tuple[str, ...] = ("INFO", "WARNING", "ERROR")


@dataclass(frozen=True)
class MigrationRule:
    """A single migration check rule.

    ``pattern`` is matched against each logical line of a file: one statement, with the physical lines of a
    bracketed or continued statement joined by a space and without comments; ``^`` matches at the start of
    one. A finding is reported on the physical line where the match starts, or where its ``at`` group starts
    when the pattern names one. String literals are blanked to ``""`` unless ``in_strings`` is set, for rules
    that are about what a string holds, such as an environment variable name; such a rule still reports only a
    match that starts in code, not one inside a docstring or other string. ``skip_signatures`` ignores matches
    in the parameter list of a ``def`` or ``lambda``. When ``requires`` is set, the
    rule only applies to files in which ``requires`` matches somewhere (multiline mode), e.g. files that also
    import ``swgoh_comlink``. Several rules may share an ``id`` when each names its own replacement; they share
    the ``summary`` shown by ``--list-rules``, which defaults to ``message``.
    """

    id: str
    pattern: str
    severity: str  # "ERROR", "WARNING", "INFO"
    message: str
    suggestion: str
    requires: str | None = None
    in_strings: bool = False
    summary: str = ""
    skip_signatures: bool = False


# Files that use this package: the httpx rules only apply there, so a project's unrelated httpx code is not flagged.
_IMPORTS_SWGOH_COMLINK = r"^\s*(?:from|import)\s+swgoh_comlink\b"


def _from_import(module: str, name: str) -> str:
    """A pattern for ``from <module> import ... <name>``, also as one of several names or inside parentheses."""
    return rf"from\s+{module}\s+import\s+(?:\(\s*)?(?:\w+(?:\s+as\s+\w+)?\s*,\s*)*{name}\b"


def _nested_brackets(levels: int) -> str:
    """A pattern for a ``(...)`` group whose content nests at most *levels* - 1 more groups.

    Every repetition is possessive and starts with a character the other alternative cannot, so a failed
    match gives up in linear time.
    """
    inner = r"[^()]*+"
    for _ in range(levels - 1):
        inner = rf"(?:[^()]++|\({inner}\))*+"
    return rf"\({inner}\)"


# log_level among the arguments of a get_logger() call, which may hold brackets nested three deep. Words are
# consumed whole, so the lazy loop tries \blog_level\b at the start of each word and nowhere else.
_DEP004_PATTERN = rf"get_logger\s*\((?:[^()\w]++|\w++|{_nested_brackets(3)})*?\blog_level\b"


#: The deprecated camelCase method aliases of both clients, and the method each one calls.
CAMEL_CASE_METHODS: dict[str, str] = {
    "getEnums": "get_enums",
    "getEvents": "get_events",
    "getGameData": "get_game_data",
    "getLocalization": "get_localization",
    "getLocalizationBundle": "get_localization",
    "getGameMetaData": "get_game_metadata",
    "getMetaData": "get_game_metadata",
    "getPlayer": "get_player",
    "getPlayerArena": "get_player_arena",
    "getPlayerArenaProfile": "get_player_arena",
    "getGuild": "get_guild",
    "getGuildByName": "get_guilds_by_name",
    "getGuildByCriteria": "get_guilds_by_criteria",
    "getLeaderboard": "get_leaderboard",
    "getGacLeaderboard": "get_leaderboard",
    "getGuildLeaderboard": "get_guild_leaderboard",
    "getVersion": "get_latest_game_data_version",
}

#: The deprecated camelCase keyword arguments: alias -> (method, keyword).
CAMEL_CASE_KEYWORDS: dict[str, tuple[str, str]] = {
    "playerDetailsOnly": ("get_player_arena", "player_details_only"),
    "includeRecent": ("get_guild", "include_recent_guild_activity_info"),
}

#: The deprecated HMAC environment variable names and their replacements.
LEGACY_ENV_VARS: dict[str, str] = {"ACCESS_KEY": "COMLINK_ACCESS_KEY", "SECRET_KEY": "COMLINK_SECRET_KEY"}


#: Legacy ``Constants`` attribute names that are not in the legacy name map, so ``Constants.get()`` does not resolve
#: them either: name -> what to write instead.
_UNMAPPED_LEGACY_NAMES: dict[str, str] = {"Help": "Remove the reference: there is no Help collection."}


def _legacy_constant_rules() -> list[MigrationRule]:
    """DEP010, one rule per name of the ``Constants`` legacy name map, so the rule cannot drift from the map.

    These names were collection attributes of ``Constants``; they are not any more, so reading one raises
    ``AttributeError``. ``Constants.get("<name>")`` still resolves the mapped ones, and DEP012 reports that as
    INFO. The rule applies only to files that import swgoh_comlink. ``h.Constants.Guild`` is a finding, as a
    module import qualifies the name, but ``AppConstants.Guild`` is not: the lookbehind follows the literal
    ``Constants`` so the pattern keeps its fast literal prefix.
    """
    summary = "Constants.<legacy collection name> raises AttributeError."
    suggestions = {
        **{
            name: f'Use DataItems.{member}, or Constants.get("{name}") where the name is a string.'
            for name, member in _LEGACY_NAME_MAP.items()
        },
        **_UNMAPPED_LEGACY_NAMES,
    }
    return [
        MigrationRule(
            id="DEP010",
            pattern=rf"Constants(?<!\wConstants)\.{re.escape(name)}\b",
            severity="ERROR",
            message=f"Constants.{name} raises AttributeError: legacy collection names are not Constants attributes.",
            suggestion=suggestion,
            requires=_IMPORTS_SWGOH_COMLINK,
            summary=summary,
        )
        for name, suggestion in suggestions.items()
        # "None" is in the map for Constants.get("None"); Constants.None is a syntax error.
        if not keyword.iskeyword(name)
    ]


def _v3_removal_rules() -> list[MigrationRule]:
    """DEP050 to DEP052 and DEP060: spellings that warn in v2.10 and are removed in v3."""
    method_summary = "Deprecated camelCase client method alias, removed in v3."
    keyword_summary = "Deprecated camelCase keyword argument, removed in v3."
    env_summary = "Reads ACCESS_KEY or SECRET_KEY, deprecated HMAC environment variable names removed in v3."
    # os.environ[...], os.environ.get(...) or os.getenv(...), also after "from os import environ, getenv".
    environ_read = r"(?:environ\s*(?:\[|\.\s*get\s*\()|getenv\s*\()\s*[rRuU]?[\"']{1,3}"
    return [
        *(
            MigrationRule(
                id="DEP050",
                pattern=rf"\.\s*{alias}\s*\(",
                severity="WARNING",
                message=f"{alias}() is deprecated and will be removed in v3.",
                suggestion=f"Call {target}() instead: it takes the same arguments.",
                summary=method_summary,
            )
            for alias, target in CAMEL_CASE_METHODS.items()
        ),
        *(
            MigrationRule(
                id="DEP051",
                pattern=rf"[(,]\s*(?P<at>{alias})\s*=(?!=)",
                severity="WARNING",
                message=f"The {alias}= keyword is deprecated and will be removed in v3.",
                suggestion=f"Pass {keyword}= to {method}() instead.",
                summary=keyword_summary,
                skip_signatures=True,
            )
            for alias, (method, keyword) in CAMEL_CASE_KEYWORDS.items()
        ),
        MigrationRule(
            id="DEP052",
            pattern=r"\.\s*get_name_spaces\s*\(",
            severity="WARNING",
            message="get_name_spaces() is deprecated and will be removed in v3.",
            suggestion="Remove the call: the route has been removed from the Comlink service and has no replacement.",
        ),
        *(
            MigrationRule(
                id="DEP060",
                pattern=rf"{environ_read}{name}[\"']",
                severity="WARNING",
                message=f"Reads {name}, a deprecated name for the HMAC key that is no longer read in v3.",
                suggestion=(
                    f"Rename the variable to {replacement}. The clients read COMLINK_ACCESS_KEY and "
                    "COMLINK_SECRET_KEY themselves when no keys are passed."
                ),
                in_strings=True,
                summary=env_summary,
            )
            for name, replacement in LEGACY_ENV_VARS.items()
        ),
    ]


RULES: list[MigrationRule] = [
    # ── Import-related rules ──────────────────────────────────────────
    MigrationRule(
        id="DEP001",
        pattern=_from_import(r"swgoh_comlink\.helpers", "Constants"),
        severity="INFO",
        message="Direct import of Constants from helpers.",
        suggestion=(
            "Constants is still available from swgoh_comlink.helpers. "
            "For game data collection values, prefer DataItems instead."
        ),
    ),
    MigrationRule(
        id="DEP002",
        pattern=r"^\s*import\s+requests\b",
        severity="WARNING",
        message="Import of 'requests' library detected.",
        suggestion=(
            "swgoh_comlink v2.x uses httpx2 instead of requests. Remove 'import requests' if it was only used "
            "for swgoh_comlink."
        ),
    ),
    MigrationRule(
        id="DEP003",
        pattern=r"requests\.RequestException",
        severity="WARNING",
        message="Use of requests.RequestException detected.",
        suggestion=(
            "Catch SwgohComlinkException instead: the clients wrap network errors in it, so the HTTP library's "
            "own exception never reaches your code."
        ),
    ),
    MigrationRule(
        id="DEP004",
        pattern=_DEP004_PATTERN,
        severity="WARNING",
        message="get_logger() called with log_level parameter.",
        suggestion=(
            "get_logger() no longer accepts log_level. Configure logging via "
            "the standard logging module: logging.basicConfig(level=logging.DEBUG)"
        ),
    ),
    MigrationRule(
        id="DEP005",
        pattern=_from_import(r"swgoh_comlink\.globals", "get_logger"),
        severity="INFO",
        message="Import of get_logger from globals.",
        suggestion=(
            "get_logger() is a thin wrapper around logging.getLogger(). Consider using logging.getLogger() directly."
        ),
    ),
    # ── Constants collection attribute usage ───────────────────────────
    # Generated from the Constants legacy name map; see _legacy_constant_rules().
    *_legacy_constant_rules(),
    MigrationRule(
        id="DEP011",
        pattern=r"Constants\.Segment[1-4]\b",
        severity="INFO",
        message="Use of Constants.SegmentN detected.",
        suggestion=(
            "Consider using DataItems.SEGMENT1, DataItems.SEGMENT2, etc. Constants.SegmentN still works via the facade."
        ),
    ),
    MigrationRule(
        id="DEP012",
        pattern=r"Constants\.get\(",
        severity="INFO",
        message="Use of Constants.get() string-based resolver.",
        suggestion=(
            "Constants.get() still works and accepts both old Constants names "
            "and DataItems names. Prefer using DataItems directly: "
            "DataItems.UNITS or DataItems['UNITS']."
        ),
    ),
    MigrationRule(
        id="DEP013",
        pattern=r"Constants\.get_names\(",
        severity="INFO",
        message="Use of Constants.get_names() detected.",
        suggestion="Consider using DataItems.members() for collection names.",
    ),
    # ── Stat data access ──────────────────────────────────────────────
    MigrationRule(
        id="DEP020",
        pattern=r"Constants\.STAT_ENUMS\b",
        severity="INFO",
        message="Direct access to Constants.STAT_ENUMS.",
        suggestion=(
            "Still available through the Constants facade. The canonical source "
            "is now swgoh_comlink.helpers._stat_data.STAT_ENUMS."
        ),
    ),
    MigrationRule(
        id="DEP021",
        pattern=r"Constants\.STATS\b",
        severity="INFO",
        message="Direct access to Constants.STATS.",
        suggestion=(
            "Still available through the Constants facade. The canonical source "
            "is now swgoh_comlink.helpers._stat_data.STATS."
        ),
    ),
    MigrationRule(
        id="DEP022",
        pattern=r"Constants\.UNIT_STAT_ENUMS_MAP\b",
        severity="INFO",
        message="Direct access to Constants.UNIT_STAT_ENUMS_MAP.",
        suggestion=(
            "Still available through the Constants facade. The canonical source "
            "is now swgoh_comlink.helpers._stat_data.UNIT_STAT_ENUMS_MAP."
        ),
    ),
    # ── Client lifecycle ──────────────────────────────────────────────
    MigrationRule(
        id="DEP030",
        pattern=r"(?<!with\s)SwgohComlink\(\)",
        severity="INFO",
        message="SwgohComlink instantiation without context manager.",
        suggestion=("Consider using 'with SwgohComlink() as comlink:' for automatic connection cleanup."),
    ),
    # ── HTTP library: httpx -> httpx2 (v2.10) ─────────────────────────
    MigrationRule(
        id="DEP040",
        pattern=r"^\s*(?:import\s+httpx\b|from\s+httpx\s+import\b)",
        severity="INFO",
        message="Import of 'httpx' in a file that uses swgoh_comlink.",
        suggestion=(
            "swgoh_comlink v2.10+ runs on httpx2. If this import is for objects you pass to or get from "
            "swgoh_comlink, import httpx2 instead. See the migration guide, section 'v2.10: httpx2 replaces httpx'."
        ),
        requires=_IMPORTS_SWGOH_COMLINK,
    ),
    MigrationRule(
        id="DEP041",
        pattern=(
            r"\bhttpx\.(?:Limits|Response|HTTPStatusError|RequestError|Client|AsyncClient|HTTPTransport|"
            r"AsyncHTTPTransport)\b"
        ),
        severity="WARNING",
        message="httpx type used in a file that uses swgoh_comlink.",
        suggestion=(
            "swgoh_comlink v2.10+ creates and accepts httpx2 objects: use httpx2.Limits for limits=, and "
            "httpx2 types for isinstance checks, except clauses and transports. httpx types never match httpx2 "
            "objects. Better still, catch SwgohComlink* exceptions and use their attributes."
        ),
        requires=_IMPORTS_SWGOH_COMLINK,
    ),
    MigrationRule(
        id="DEP042",
        pattern=r"""getLogger\(\s*["']http(?:x|core)(?:\.[\w.]*)?["']""",
        severity="INFO",
        message="Configuration of the 'httpx' / 'httpcore' loggers.",
        suggestion=(
            "swgoh_comlink v2.10+ logs requests through httpx2: its loggers are 'httpx2' and 'httpcore2'. "
            "Settings on 'httpx' / 'httpcore' no longer affect swgoh_comlink's requests."
        ),
        in_strings=True,
    ),
    # ── Removed in v3 (warning since v2.10) ───────────────────────────
    *_v3_removal_rules(),
]
