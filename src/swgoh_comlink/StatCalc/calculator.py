from __future__ import annotations

import contextvars
import functools
import hashlib
import inspect
import json
import logging
import math
import re
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field
from typing import Any, Concatenate, ParamSpec, TypeVar, cast, overload

from .._base import _warn_legacy_backend
from .._http import httpx
from .._modelguard import rejects_models
from .._wiretypes import WirePlayerProfile, WireUnit
from ..exceptions import SwgohComlinkValueError
from ..helpers._stat_data import STATS as _CANONICAL_STATS
from ._datacron import STAT_PERCENT_OF_BASE as _MOD_STAT_PERCENT_OF_BASE
from ._datacron import STAT_SPLITS as _MOD_STAT_SPLITS
from ._datacron import resolve_datacron_stats
from ._overcharge import resolve_overcharge_stats
from .data_builder._builder_base import _build_era_tables

# Largest game data body accepted, counted after any Content-Encoding is decoded
# (gameData.json is about 1.6 MB).
_MAX_GAMEDATA_BYTES = 64 * 1024 * 1024
_GAMEDATA_TIMEOUT = 30.0
# Collections published beside gameData.json, as raw game data, that the Era and Overcharge tables are
# built from. gameData.json itself has neither table.
_ERA_COLLECTIONS: tuple[str, ...] = ("eraDefinition", "overchargeDefinition", "overchargeStatGroup", "table")
# How many unknown definition ids calc_roster_stats names in its warning.
_UNKNOWN_UNITS_SHOWN = 5
_SHA256_HEX = re.compile(r"[0-9a-f]{64}")


# Character stat ids whose final value is added to another stat (Physical and Special Critical
# Chance to Critical Rating, Physical and Special Critical Avoidance to Critical Avoidance Rating).
_FLAT_STAT_IDS: dict[str, str] = {"21": "14", "22": "15", "35": "39", "36": "40"}

# Stand-in for a stat id missing from StatCalc.STATS_NAME_MAP; only ever read.
_NO_STAT_INFO: dict[str, Any] = {}

# Strength, Agility and Tactics: gear adds these to the base stats rather than the gear stats.
_PRIMARY_ATTRIBUTE_IDS = frozenset({"2", "3", "4"})

# Loaned Era units fight at 7 stars whatever the Era level, as in-game readings show; an Era
# level's ``rarity`` is what the player's own Era units need to reach it.
_LOANED_UNIT_RARITY = 7

# Buckets kept beside ``final`` and never summed into it. Each holds what its source alone adds to
# ``final``: a datacron and Overcharge belong to different game modes, so they are never added together.
_SIDE_BUCKETS: tuple[str, ...] = ("datacron", "overcharge")

_NO_OVERCHARGE_TABLES = (
    "The game data has no Overcharge tables; use the game data StatCalc downloads by default, "
    "or build it with GameDataBuilder from Comlink 4.6.0 or later"
)

# 10 ** digits for the precisions StatCalc._floor is called with.
_POWERS_OF_TEN: tuple[int, ...] = tuple(10**digits for digits in range(9))


def _check_fetch_options(
    game_data: dict[str, Any] | None, game_data_url: str | None, expected_sha256: str | None
) -> str | None:
    """Validate the game data fetch options and return *expected_sha256* normalised to lower case.

    Raises:
        SwgohComlinkValueError: A fetch option was combined with *game_data*, or
            *expected_sha256* is not 64 hex digits.
    """
    if game_data is not None and (game_data_url is not None or expected_sha256 is not None):
        raise SwgohComlinkValueError("game_data_url and expected_sha256 apply only when game_data is not given")
    if expected_sha256 is None:
        return None
    normalized = expected_sha256.strip().lower()
    if not _SHA256_HEX.fullmatch(normalized):
        raise SwgohComlinkValueError("expected_sha256 must be a SHA-256 digest of 64 hexadecimal digits")
    return normalized


def _str_keyed(value: Any) -> Any:
    """Return *value* with every nested dict keyed by ``str``, never modifying *value*.

    Containers that already qualify are returned as is, so JSON-parsed game data is used
    without copying; only a dict or list holding a non-``str`` key somewhere below it is
    rebuilt.
    """
    if isinstance(value, dict):
        if all(type(k) is str and _str_keyed(v) is v for k, v in value.items()):
            return value
        return {str(k): _str_keyed(v) for k, v in value.items()}
    if isinstance(value, list):
        if all(_str_keyed(v) is v for v in value):
            return value
        return [_str_keyed(v) for v in value]
    return value


def _int_keyed_mod_gp(table: Any) -> dict[tuple[int, int, int], Any]:
    """Flatten ``modRarityLevelTierGP`` to ``{(pips, level, tier): GP}`` with int keys.

    Only entries whose three keys are canonical int strings (``str(int(key)) == key``) are
    included, so looking up int keys gives exactly what the nested ``_table_get`` lookups
    give. Other keys, and tables of any other shape, are left to those lookups.
    """
    if not isinstance(table, dict):
        return {}
    flat: dict[tuple[int, int, int], Any] = {}
    for pips, levels in table.items():
        if not (_is_int_key(pips) and isinstance(levels, dict)):
            continue
        for level, tiers in levels.items():
            if not (_is_int_key(level) and isinstance(tiers, dict)):
                continue
            for tier, gp in tiers.items():
                if _is_int_key(tier):
                    flat[int(pips), int(level), int(tier)] = gp
    return flat


def _is_int_key(key: str) -> bool:
    """Return True if *key* is the str form of an int, as JSON object keys of int ids are."""
    try:
        return str(int(key)) == key
    except ValueError:
        return False


@dataclass(frozen=True, slots=True)
class _GameData:
    """One loaded set of game data: the tables a calculation reads and the indexes built from them.

    :meth:`StatCalc.set_game_data` builds a whole instance and then replaces the previous one with a
    single assignment, so no reader ever sees tables from two different game data payloads. Neither an
    instance nor the tables it holds are modified after it is built, apart from ``skill_gp_memo``, which
    only ever gains entries derived from the tables.
    """

    unit_data: dict[str, Any]
    gear_data: dict[str, Any]
    mod_set_data: dict[str, Any]
    cr_tables: dict[str, Any]
    gp_tables: dict[str, Any]
    relic_data: dict[str, Any]
    # Per-unit {skill id: skill definition}.
    skill_index: dict[str, dict[Any, dict[str, Any]]]
    # ``modRarityLevelTierGP`` flattened to {(pips, level, tier): GP}.
    mod_gp_index: dict[tuple[int, int, int], Any]
    # {stat group id: {"tierLevels": [...], "tiers": [{stat id: value}]}}; empty without Overcharge data.
    overcharge_groups: dict[str, Any]
    # {Era id: {"units", "loanedUnits", "levels"}}; empty without Era data.
    eras: dict[str, Any]
    # {(unit id, skill id, int tier): GP}, filled in as skills are first calculated. Each entry is a
    # pure function of the tables above, so threads that fill the same entry store the same value.
    # Not an init field, so ``dataclasses.replace`` starts a new, empty memo.
    skill_gp_memo: dict[tuple[str, Any, int], Any] = field(default_factory=dict, init=False, repr=False, compare=False)

    @classmethod
    def build(cls, game_data: dict[str, Any]) -> _GameData:
        """Build the tables and indexes from a validated *game_data* payload, without modifying it."""
        # Lookups use str keys only, so tables with int keys are rebuilt (not modified).
        unit_data = _str_keyed(game_data["unitData"])
        gp_tables = _str_keyed(game_data["gpTables"])
        return cls(
            unit_data=unit_data,
            gear_data=_str_keyed(game_data["gearData"]),
            mod_set_data=_str_keyed(game_data["modSetData"]),
            cr_tables=_str_keyed(game_data["crTables"]),
            gp_tables=gp_tables,
            relic_data=_str_keyed(game_data["relicData"]),
            # Reversed so the first definition of an id wins.
            skill_index={
                unit_id: {skill["id"]: skill for skill in reversed(meta["skills"]) if "id" in skill}
                for unit_id, meta in unit_data.items()
                if isinstance(meta, dict) and isinstance(meta.get("skills"), list)
            },
            mod_gp_index=_int_keyed_mod_gp(gp_tables.get("modRarityLevelTierGP")),
            overcharge_groups=_str_keyed(game_data.get("overchargeData") or {}),
            eras=_str_keyed(game_data.get("eraData") or {}),
        )

    def skill_def(self, unit_id: str, skill_id: Any) -> dict[str, Any] | None:
        """Return the unit's first skill definition with *skill_id*, or None.

        Raises:
            KeyError: *unit_id* is not in the game data, or its entry has no skill list.
        """
        index = self.skill_index.get(unit_id)
        if index is not None:
            return index.get(skill_id)
        return next((s for s in self.unit_data[unit_id]["skills"] if s["id"] == skill_id), None)


# The calculator whose public ``calc_*`` method is running in the current thread or task, with the game
# data that call started with. Module level rather than an attribute, so calculators stay picklable.
_ACTIVE_CALL: contextvars.ContextVar[tuple[StatCalc, _GameData | None] | None] = contextvars.ContextVar(
    "swgoh_comlink_statcalc_active_call", default=None
)

_P = ParamSpec("_P")
_R = TypeVar("_R")
_Calc = TypeVar("_Calc", bound="StatCalc")


def _one_game_data(method: Callable[Concatenate[_Calc, _P], _R]) -> Callable[Concatenate[_Calc, _P], _R]:
    """Make a public calculation read one set of game data from start to finish.

    The game data loaded when the outermost call starts is kept for the whole call, including the
    ``calc_*`` methods it calls on the same calculator. :meth:`StatCalc.set_game_data` called meanwhile,
    from another thread or from the calculation itself, takes effect for calls that start afterwards.
    """

    @functools.wraps(method)
    def wrapper(self: _Calc, *args: _P.args, **kwargs: _P.kwargs) -> _R:
        active = _ACTIVE_CALL.get()
        if active is not None and active[0] is self:
            return method(self, *args, **kwargs)
        token = _ACTIVE_CALL.set((self, self._data))
        try:
            return method(self, *args, **kwargs)
        finally:
            _ACTIVE_CALL.reset(token)

    return wrapper


def _table_view(field: str) -> property:
    """Read-only view of one field of the loaded game data, or ``None`` before any is loaded."""

    def view(self: StatCalc) -> Any:
        data = self._data
        return None if data is None else getattr(data, field)

    return property(view)


class _GameDataDownload:
    """Collect a streamed game data body, enforcing the size cap and optional SHA-256 check.

    Shared by the sync and async fetches: each feeds the decoded chunks it reads
    from ``iter_bytes``/``aiter_bytes`` into :meth:`feed`, then calls :meth:`parse`.
    """

    __slots__ = ("_body", "_expected_sha256", "_hasher", "_url")

    def __init__(self, url: str, expected_sha256: str | None) -> None:
        self._url = url
        self._expected_sha256 = expected_sha256
        self._hasher = hashlib.sha256() if expected_sha256 is not None else None
        self._body = bytearray()

    def feed(self, chunk: bytes) -> None:
        """Append *chunk*, raising once the body passes ``_MAX_GAMEDATA_BYTES``."""
        if len(self._body) + len(chunk) > _MAX_GAMEDATA_BYTES:
            raise SwgohComlinkValueError(
                f"Game data from {self._url} exceeds the {_MAX_GAMEDATA_BYTES} bytes limit; download aborted"
            )
        self._body += chunk
        if self._hasher is not None:
            self._hasher.update(chunk)

    def parse(self) -> Any:
        """Check the SHA-256 digest, if one was expected, then decode the body as JSON."""
        if self._hasher is not None and (actual := self._hasher.hexdigest()) != self._expected_sha256:
            raise SwgohComlinkValueError(
                f"Game data SHA-256 mismatch for {self._url}: expected {self._expected_sha256}, got {actual}"
            )
        return json.loads(self._body.decode("utf-8"))


def _era_tables(downloads: Mapping[str, _GameDataDownload]) -> dict[str, Any]:
    """Build the Era and Overcharge tables from *downloads*, keyed by collection name."""
    return _build_era_tables({name: download.parse()["data"] for name, download in downloads.items()})


class StatCalc:
    """SWGOH stat calculator

    Args:
        game_data: Optional preloaded game data payload. If omitted, the
            calculator fetches the latest payload from the swgoh-utils
            GitHub game data repository, with the Era and Overcharge data
            published beside it.
        game_data_url: Keyword-only. URL to fetch the game data from instead
            of the latest ``main`` of swgoh-utils/gamedata, such as a mirror
            or a fork. Only used when *game_data* is omitted. Only this one
            file is fetched, so Overcharge needs it to hold those tables.
        expected_sha256: Keyword-only. Hex SHA-256 digest the fetched body
            must match; checked before parsing. Only used when *game_data*
            is omitted. As the digest covers one file, no other is fetched:
            the Era and Overcharge data is left out.
    """

    _FIXED_GAME_STYLE = True
    _FIXED_PERCENT_VALS = True
    _FIXED_CALC_GP = True

    _DEFAULT_GAMEDATA_URL = "https://raw.githubusercontent.com/swgoh-utils/gamedata/main/gameData.json"
    _LOGGER = logging.getLogger(__name__)

    STATS_NAME_MAP: dict[str, dict[str, Any]] = _CANONICAL_STATS

    # Tables set_game_data requires; each must be present and not None.
    _REQUIRED_TABLES: tuple[str, ...] = ("unitData", "gearData", "modSetData", "crTables", "gpTables", "relicData")

    # The loaded tables under the attribute names they had before they moved into ``_GameData``. They
    # show the latest game data and cannot be assigned; calculations read ``_tables()`` instead.
    _unit_data = _table_view("unit_data")
    _gear_data = _table_view("gear_data")
    _mod_set_data = _table_view("mod_set_data")
    _cr_tables = _table_view("cr_tables")
    _gp_tables = _table_view("gp_tables")
    _relic_data = _table_view("relic_data")
    _skill_index = _table_view("skill_index")
    _mod_gp_index = _table_view("mod_gp_index")

    def __init__(
        self,
        game_data: dict[str, Any] | None = None,
        *,
        game_data_url: str | None = None,
        expected_sha256: str | None = None,
    ) -> None:
        """Initialize a calculator instance.

        Args:
            game_data: Optional game data payload to load immediately.
            game_data_url: URL to fetch the game data from when *game_data* is
                omitted. Defaults to the latest ``main`` of swgoh-utils/gamedata.
            expected_sha256: Hex SHA-256 digest the fetched body must match.

        Raises:
            SwgohComlinkValueError: *expected_sha256* is malformed, a fetch option
                is combined with *game_data*, the fetched body is larger than
                64 MiB, or its digest does not match *expected_sha256*.
            RuntimeError: The game data could not be fetched or parsed.
        """
        expected_sha256 = _check_fetch_options(game_data, game_data_url, expected_sha256)
        self._data: _GameData | None = None
        # Whether players' Overcharge was already reported as left out with the loaded game data.
        self._overcharge_warned = False

        if game_data is None:
            self._LOGGER.info("No game data provided, loading from GitHub")
            game_data = self._fetch_game_data_from_github(game_data_url, expected_sha256)
        else:
            self._LOGGER.debug("Using caller-provided game data")
        self.set_game_data(game_data)

    def set_game_data(self, game_data: dict[str, Any]) -> None:
        """Set or replace the game data used by this calculator.

        Safe to call while other threads are calculating: a calculation that has
        already started finishes with the game data it started with, and
        calculations that start afterwards use the new game data.

        Args:
            game_data: Game data payload containing unit, gear, CR, GP, relic,
                and mod set tables, and optionally the ``overchargeData`` and
                ``eraData`` tables, which Overcharge and :meth:`calc_era_stats`
                need. The default download and :class:`GameDataBuilder` provide
                them; ``gameData.json`` alone does not.

        Raises:
            SwgohComlinkValueError: A required table is missing or ``None``. The
                previously loaded game data, if any, is kept.
        """
        missing = [key for key in self._REQUIRED_TABLES if game_data.get(key) is None]
        if missing:
            raise SwgohComlinkValueError(f"Game data is missing required table(s): {', '.join(missing)}")
        data = _GameData.build(game_data)
        # Every table is replaced by this one assignment, so a calculation in another thread never reads
        # some tables from the previous game data and some from this one.
        self._data = data
        self._overcharge_warned = False
        self._LOGGER.info(
            "Game data loaded: units=%d gear=%d mod_sets=%d",
            len(data.unit_data),
            len(data.gear_data),
            len(data.mod_set_data),
        )

    @rejects_models
    @_one_game_data
    def calc_char_stats(
        self,
        unit: WireUnit | dict[str, Any],
        datacron: dict[str, Any] | None = None,
        *,
        overcharge: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Calculate stats and GP for a character unit.

        Args:
            unit: Character object in either normalized (`defId`) or raw game
                format (`definitionId`), such as an entry of a player's `rosterUnit`.
            datacron: Optional datacron object, as found in a player's
                `datacron` collection. When given, `stats` gains a `datacron`
                bucket holding what that datacron adds to this unit. The bucket
                is not summed into `final`; `final + datacron` is the unit's
                value with the datacron applied, for every stat.
            overcharge: Keyword-only. Optional Overcharge status of the unit: its
                entry in a player's `eraUnitStatus`. An entry of
                `loanedEraUnitStatus` belongs to a loaned unit, not to the
                roster's unit of the same name. When given, `stats` gains an `overcharge` bucket holding what
                Overcharge adds to this unit, kept beside `final` as the
                `datacron` bucket is. Overcharge applies in Era Arena and the
                Coliseum, where datacrons do not: when both are given, each
                bucket holds what it adds to `final` on its own, and the two
                are not meant to be added together. :meth:`calc_era_stats`
                builds a player's Era units for those modes.

        Returns:
            The input unit with `stats` and `gp` keys added, containing the calculated stats and GP.
            Those keys are not part of the service's response, so read them from the returned value.

        Raises:
            SwgohComlinkValueError: *overcharge* is given and the game data has no
                Overcharge tables.
        """
        data = self._tables()
        if overcharge is not None:
            self._require_overcharge_tables()
        self._LOGGER.debug("Calculating character stats")
        # A wire.Unit is a plain dict at runtime. The keys added below are not part of its type, which is
        # why the unit is returned as a dictionary.
        unit = cast(dict[str, Any], unit)
        char = self._normalize_char(unit)

        stats: dict[str, Any] = self._get_char_raw_stats(char)
        stats = self._calculate_base_stats(stats, char["level"], char["defId"])
        stats["mods"] = self._calculate_mod_stats(stats["base"], char)
        if datacron is not None:
            stats["datacron"] = resolve_datacron_stats(datacron, char, self._unmodded_total(stats))
        if overcharge is not None:
            stats["overcharge"] = resolve_overcharge_stats(overcharge, data.overcharge_groups, stats["base"])
        stats = self._format_stats(stats, char["level"])

        stats = self._rename_stats(stats)

        unit["stats"] = stats

        if self._FIXED_CALC_GP:
            unit["gp"] = self._calc_char_gp(char)
            stats["gp"] = unit["gp"]

        return unit

    @rejects_models
    @_one_game_data
    def calc_ship_stats(
        self, unit: WireUnit | dict[str, Any], crew_member: list[WireUnit] | list[dict[str, Any]]
    ) -> dict[str, Any]:
        """Calculate stats and GP for a ship unit.

        Args:
            unit: Ship object in either normalized (`defId`) or raw game format.
            crew_member: Crew member list for the ship. Crew need not be
                pre-calculated with :meth:`calc_char_stats`: a crew member
                without a `gp` value has it computed here, on a copy, so the
                caller's crew dicts are not modified.

        Returns:
            The input unit with `stats` and `gp` keys added, containing the calculated stats and GP.
            Those keys are not part of the service's response, so read them from the returned value.
        """
        self._require_game_data()
        self._LOGGER.debug("Calculating ship stats with %d crew", len(crew_member))
        # A wire.Unit is a plain dict at runtime. The keys added below are not part of its type, which is
        # why the unit is returned as a dictionary.
        unit = cast(dict[str, Any], unit)
        ship, crew = self._normalize_ship_and_crew(unit, cast(list[dict[str, Any]], crew_member))

        stats: dict[str, Any] = self._get_ship_raw_stats(ship, crew)
        stats = self._calculate_base_stats(stats, ship["level"], ship["defId"])
        stats = self._format_stats(stats, ship["level"])

        unit["stats"] = stats

        if self._FIXED_CALC_GP:
            for member in crew:
                if member.get("gp") is None:
                    member["gp"] = self._calc_char_gp(member)
            unit["gp"] = self._calc_ship_gp(ship, crew)
            stats["gp"] = unit["gp"]

        return unit

    @rejects_models
    @_one_game_data
    def calc_roster_stats(
        self,
        units: Any,
        datacron: dict[str, Any] | None = None,
        *,
        overcharge: Iterable[Mapping[str, Any]] | None = None,
    ) -> Any:
        """Calculate stats for all units in a roster-like payload.

        Args:
            units: Either a list of units or a legacy dict keyed by unit id.
            datacron: Optional datacron object to apply to every character, as
                in :meth:`calc_char_stats`. Ships get no `datacron` bucket and
                their stats are unchanged: no game mode applies a datacron to
                a fleet.
            overcharge: Keyword-only. Optional Overcharge statuses of the
                roster's units: the player's `eraUnitStatus`. Each unit with an
                entry gets an `overcharge` bucket, as in :meth:`calc_char_stats`.
                Do not pass `loanedEraUnitStatus`: loaned units are not the
                roster's units of the same name (see :meth:`calc_era_stats`).

        Returns:
            Input object with `stats` and `gp` fields added for each unit. Ships
            whose crew is not fully present in a list-format roster are skipped
            (no `stats` or `gp` added) and a warning is logged. So are units
            that are not in the game data, for which one warning per call lists
            how many were skipped; refresh the game data when that happens.

            A bare roster does not say which of its units are the player's Era
            units, which add nothing to the player's Galactic Power, so every
            unit keeps its `gp`. Use :meth:`calc_player_stats` on the player
            object for GP that adds up to the player's Galactic Power.

        Raises:
            SwgohComlinkValueError: *overcharge* is given and the game data has no
                Overcharge tables.
        """
        data = self._tables()
        self._LOGGER.debug("Calculating roster stats")
        if overcharge is not None:
            self._require_overcharge_tables()
        statuses = {status.get("unitBaseId"): status for status in overcharge or ()}

        if isinstance(units, list):
            ships: list[tuple[dict[str, Any], str, dict[str, Any]]] = []
            crew: dict[str, dict[str, Any]] = {}
            unknown: list[str] = []

            for unit in units:
                def_id = self._get_def_id(unit)
                if not def_id:
                    continue
                meta = data.unit_data.get(def_id)
                if not meta:
                    unknown.append(def_id)
                    continue
                if meta["combatType"] == 2:
                    ships.append((unit, def_id, meta))
                else:
                    crew[def_id] = unit
                    self._calc_roster_char(unit, datacron, statuses.get(def_id))

            if unknown:
                # Typically a stale game data snapshot on the day a new unit launches.
                self._LOGGER.warning(
                    "Skipped %d unit(s) not found in game data (first %d: %s); refresh the game data",
                    len(unknown),
                    min(len(unknown), _UNKNOWN_UNITS_SHOWN),
                    ", ".join(unknown[:_UNKNOWN_UNITS_SHOWN]),
                )

            for ship, def_id, meta in ships:
                crw = [crew[cid] for cid in meta["crew"] if cid in crew]
                if len(crw) != len(meta["crew"]):
                    # Ship stats and GP are derived from the full crew, so neither can be computed
                    self._LOGGER.warning(
                        "Skipping ship %s: %d of %d crew members found in roster",
                        def_id,
                        len(crw),
                        len(meta["crew"]),
                    )
                    continue
                unit = self.calc_ship_stats(ship, crw)

        elif isinstance(units, dict):
            for unit_id, unit_list in units.items():
                is_char = data.unit_data.get(unit_id, {}).get("combatType") == 1
                if not is_char:
                    continue
                for unit in unit_list:
                    temp_unit = {
                        "defId": unit_id,
                        "rarity": unit.get("currentRarity"),
                        "level": unit.get("currentLevel"),
                        "gear": unit.get("currentTier"),
                        "equipped": [{"equipmentId": gid} for gid in unit.get("gear", [])],
                        # Both are in the service's own shape, as a raw unit's are: the mods are read as
                        # equippedStatMod, and an ability tier is two below the one the tables are keyed by.
                        "equippedStatMod": unit.get("equippedStatMod"),
                        "skills": [{"id": skill["id"], "tier": skill["tier"] + 2} for skill in unit.get("skill", [])],
                    }
                    temp_unit = self._calc_roster_char(temp_unit, datacron, statuses.get(unit_id))
                    if "stats" in temp_unit:
                        unit["stats"] = temp_unit["stats"]
                    if "gp" in temp_unit:
                        unit["gp"] = temp_unit["gp"]

        return units

    def _calc_roster_char(
        self, unit: dict[str, Any], datacron: dict[str, Any] | None, overcharge: Mapping[str, Any] | None
    ) -> dict[str, Any]:
        # Passed only when the unit has one: an override of calc_char_stats may not accept it.
        if overcharge is None:
            return self.calc_char_stats(unit, datacron)
        return self.calc_char_stats(unit, datacron, overcharge=overcharge)

    @overload
    def calc_player_stats(
        self, /, players: WirePlayerProfile | dict[str, Any], datacron_id: str | None = None
    ) -> dict[str, Any]: ...

    @overload
    def calc_player_stats(
        self, /, players: list[WirePlayerProfile] | list[dict[str, Any]], datacron_id: str | None = None
    ) -> list[dict[str, Any]]: ...

    @rejects_models
    @_one_game_data
    def calc_player_stats(
        self,
        players: WirePlayerProfile | dict[str, Any] | list[WirePlayerProfile] | list[dict[str, Any]],
        datacron_id: str | None = None,
    ) -> Any:
        """Calculate stats for one or more player payloads.

        Each of the player's own Era units (`eraUnitStatus`) also gets an
        `overcharge` stat bucket holding what its Overcharge adds, as in
        :meth:`calc_char_stats`, if the game data has the Overcharge tables, as
        the default download and :class:`GameDataBuilder` provide. Without them, or in a subclass whose
        `calc_roster_stats` or `calc_char_stats` does not accept `overcharge`, the
        bucket is left out, and a warning is logged once if a player has
        Overcharge. Loaned units are not part of the roster: :meth:`calc_era_stats`
        returns those as well.

        Args:
            players: One player object, or a list of player objects, each with a `rosterUnit` element.
                What ``get_player()`` returns can be passed as it is.
            datacron_id: Optional id of a datacron in each player's own
                `datacron` collection. When given, every character gains a
                `datacron` stat bucket, as in :meth:`calc_char_stats`. This
                method takes an id because the collection to look it up in is
                part of the player payload; :meth:`calc_roster_stats` and
                :meth:`calc_char_stats` take the datacron object itself.

        Returns:
            The input object with `stats` and `gp` fields added for each player's roster. It is typed as a
            plain dictionary because those fields are not part of the service's response: read them from
            the returned value.

            The player's Era units, those listed in `eraUnitStatus`, get `stats` but no `gp`: they add
            nothing to the player's Galactic Power until their Era ends. The other units' `gp` then sums
            to the player's Galactic Power. A ship crewed by an Era unit keeps its `gp`.

        Raises:
            RuntimeError: If a dict player is missing a 'rosterUnit' key.
            TypeError: If the input object is not a list or dict.
            KeyError: If `datacron_id` is given and a player has no `datacron`
                collection or does not own that datacron.
        """
        if not isinstance(players, (list, dict)):
            raise TypeError("Expected a list or dict of players")

        self._require_game_data()
        self._LOGGER.debug("Calculating player stats")

        if isinstance(players, list):
            for player in players:
                self._calc_player(player, datacron_id)
            return players
        if "rosterUnit" not in players:
            raise RuntimeError("Expected a dict with a 'rosterUnit' key")
        self._calc_player(players, datacron_id)
        return players

    def _calc_player(self, player: Mapping[str, Any], datacron_id: str | None) -> None:
        """Calculate one player's roster in place: the player's own Era units get Overcharge and no `gp`."""
        roster = player.get("rosterUnit")
        datacron = self._select_datacron(player, datacron_id)
        overcharge = self._own_overcharge(player)
        # Passed only when there is some: an override of calc_roster_stats may not accept it.
        if overcharge:
            self.calc_roster_stats(roster, datacron, overcharge=overcharge)
        else:
            self.calc_roster_stats(roster, datacron)
        era_units = {status.get("unitBaseId") for status in player.get("eraUnitStatus") or ()}
        if not era_units or not isinstance(roster, list):
            return
        # After the whole roster, so a ship crewed by an Era unit has its GP from the crew's as before.
        for unit in roster:
            if self._get_def_id(unit) in era_units:
                self._drop_gp(unit)

    def _own_overcharge(self, player: Mapping[str, Any]) -> list[Mapping[str, Any]]:
        """Return the Overcharge statuses of *player*'s own Era units, or none if they cannot be applied."""
        statuses = player.get("eraUnitStatus") or []
        if not statuses or (reason := self._overcharge_obstacle()) is None:
            return statuses
        if not self._overcharge_warned and any(
            group.get("level") for status in statuses for group in status.get("statGroupStatus") or ()
        ):
            self._overcharge_warned = True
            self._LOGGER.warning("Overcharge left out of the player's stats. %s", reason)
        return []

    def _overcharge_obstacle(self) -> str | None:
        """Return why a player's Overcharge cannot be calculated, or None if it can."""
        if not self._tables().overcharge_groups:
            return _NO_OVERCHARGE_TABLES
        # A subclass may override these with the signature they had before Overcharge.
        for method in (self.calc_roster_stats, self.calc_char_stats):
            parameters = inspect.signature(method).parameters
            if "overcharge" not in parameters and all(p.kind is not p.VAR_KEYWORD for p in parameters.values()):
                return f"{type(self).__name__}.{method.__name__} does not accept 'overcharge'"
        return None

    def _require_overcharge_tables(self) -> None:
        if not self._tables().overcharge_groups:
            raise SwgohComlinkValueError(_NO_OVERCHARGE_TABLES)

    @staticmethod
    def _drop_gp(unit: dict[str, Any]) -> dict[str, Any]:
        """Remove *unit*'s `gp`, for a unit that adds nothing to the player's Galactic Power."""
        unit.pop("gp", None)
        if isinstance(stats := unit.get("stats"), dict):
            stats.pop("gp", None)
        return unit

    @staticmethod
    def _select_datacron(player: Mapping[str, Any], datacron_id: str | None) -> dict[str, Any] | None:
        """Return the datacron *datacron_id* from *player*'s collection, or None if no id is given."""
        if datacron_id is None:
            return None
        collection = player.get("datacron")
        if collection is None:
            # A player who owns no datacrons reports an empty list, not a missing key.
            raise KeyError("Player payload has no 'datacron' collection to look the datacron id up in")
        for datacron in collection:
            if datacron.get("id") == datacron_id:
                return datacron
        raise KeyError(f"Datacron {datacron_id!r} is not among the player's {len(collection)} datacrons")

    @rejects_models
    @_one_game_data
    def calc_era_stats(
        self, player: WirePlayerProfile | dict[str, Any], era_id: str | None = None
    ) -> list[dict[str, Any]]:
        """Calculate a player's Era units as they fight in Era Arena and the Coliseum.

        Those modes apply each unit's Overcharge and no mods or datacrons. Two kinds of
        unit take part:

        - **The player's own Era units**, read from `rosterUnit`, whose level, gear and
          relic the game keeps at the unit's Era level.
        - **Loaned units**, which are not in the roster. Each is built from the Era level
          the player's loaned units share (`loanedUnitEraLevel`): that level's unit level,
          gear tier, the first gear slots of that tier and relic tier, at 7 stars. A copy
          of the same character in the roster is a separate unit with its own gear and
          mods, and plays no part here.

        Args:
            player: A player object, as ``get_player()`` returns it. It is not modified.
            era_id: The Era to calculate, for a player payload that does not name
                one. Defaults to the player's current Era (`eraStatusId`), the only
                one the payload holds Era levels and Overcharge for.

        Returns:
            One normalized unit (`defId`, `rarity`, `level`, `gear`, `equipped`, `relic`)
            per Era unit, the player's own first, each with `loaned`, `eraLevel` and
            `stats` keys. `stats["final"]` holds the unit without mods and
            `stats["overcharge"]` what Overcharge adds, so `final + overcharge` is the
            unit in those modes. No unit carries `gp`: neither Era units nor loaned units
            add to the player's Galactic Power. Abilities are left out, as they do not
            change stats.

        Raises:
            SwgohComlinkValueError: No Era is given and the player has none, *era_id* is
                not the player's current Era, or the game data has no Era or Overcharge
                tables or does not know the Era.
        """
        data = self._tables()
        if not data.eras or not data.overcharge_groups:
            raise SwgohComlinkValueError(
                "The game data has no Era or Overcharge tables; use the game data StatCalc downloads by default, "
                "or build it with GameDataBuilder from Comlink 4.6.0 or later"
            )
        player = cast(dict[str, Any], player)
        current_era = player.get("eraStatusId")
        if era_id and current_era and era_id != current_era:
            raise SwgohComlinkValueError(f"{era_id!r} is not the player's current Era, {current_era!r}")
        era_id = era_id or current_era
        if not era_id:
            raise SwgohComlinkValueError("The player has no current Era; pass era_id")
        era = data.eras.get(era_id)
        if era is None:
            raise SwgohComlinkValueError(f"Era {era_id!r} is not in the game data; refresh the game data")

        roster = {self._get_def_id(unit): unit for unit in player.get("rosterUnit") or ()}
        results: list[dict[str, Any]] = []

        own_status = {s.get("unitBaseId"): s for s in player.get("eraUnitStatus") or ()}
        for base_id in era["units"]:
            if (unit := roster.get(base_id)) is None:
                continue
            char = self._normalize_char(unit)
            # Era modes apply no mods.
            char["mods"] = None
            char["equippedStatMod"] = None
            status = own_status.get(base_id) or {}
            char["loaned"] = False
            char["eraLevel"] = status.get("eraLevel")
            results.append(self._drop_gp(self.calc_char_stats(char, overcharge=status)))

        loaned_level = player.get("loanedUnitEraLevel")
        build = era["levels"].get(str(loaned_level))
        if build is None:
            self._LOGGER.warning("No Era level %r in Era %s; loaned units skipped", loaned_level, era_id)
            return results
        loaned_status = {s.get("unitBaseId"): s for s in player.get("loanedEraUnitStatus") or ()}
        for base_id in era["loanedUnits"]:
            if base_id not in data.unit_data:
                self._LOGGER.warning("Loaned unit %s is not in the game data; skipped", base_id)
                continue
            char = self._loaned_unit(base_id, build)
            char["eraLevel"] = loaned_level
            results.append(self._drop_gp(self.calc_char_stats(char, overcharge=loaned_status.get(base_id) or {})))
        return results

    def _loaned_unit(self, base_id: str, build: Mapping[str, Any]) -> dict[str, Any]:
        """Return a normalized unit as an Era level *build* fixes it, at the loaned units' rarity."""
        gear = int(build["gear"])
        gear_set = self._table_get(self._tables().unit_data[base_id]["gearLvl"], gear, {}).get("gear", [])
        return {
            "defId": base_id,
            "rarity": _LOANED_UNIT_RARITY,
            "level": int(build["unitLevel"]),
            "gear": gear,
            # Slots fill in order: in-game readings match the first slots of the tier, and no other set.
            "equipped": [
                {"equipmentId": gear_id, "slot": slot}
                for slot, gear_id in enumerate(gear_set[: int(build["gearPieces"])])
            ],
            "relic": {"currentTier": int(build["relic"])},
            "skills": [],
            "loaned": True,
        }

    @staticmethod
    def _unmodded_total(stats: dict[str, Any]) -> dict[str, float]:
        """Return the per-stat sum of base and gear, excluding mods, in unscaled space.

        Datacron percentages resolve against this total; in-game readings show
        that mods do not count toward it.
        """
        total = dict(stats["base"])
        for stat_id, value in stats.get("gear", {}).items():
            total[stat_id] = total.get(stat_id, 0) + value
        return total

    @rejects_models
    @_one_game_data
    def calc_char_gp(self, char: WireUnit | dict[str, Any]) -> int:
        """Calculate GP for a character.

        Args:
            char: Character object in normalized or raw format.

        Returns:
            Character GP value.
        """
        self._require_game_data()
        return self._calc_char_gp(self._normalize_char(cast(dict[str, Any], char)))

    @rejects_models
    @_one_game_data
    def calc_ship_gp(self, ship: WireUnit | dict[str, Any], crew: list[WireUnit] | list[dict[str, Any]]) -> int:
        """Calculate GP for a ship.

        Args:
            ship: Ship object in normalized or raw format.
            crew: Crew member list corresponding to the ship.

        Returns:
            Ship GP value.
        """
        self._require_game_data()
        normalized_ship, normalized_crew = self._normalize_ship_and_crew(
            cast(dict[str, Any], ship), cast(list[dict[str, Any]], crew)
        )
        for c in normalized_crew:
            c["gp"] = self._calc_char_gp(c)
        return self._calc_ship_gp(normalized_ship, normalized_crew)

    def _require_game_data(self) -> None:
        self._tables()

    def _tables(self) -> _GameData:
        """Return the game data to calculate with.

        Inside a public ``calc_*`` call this is the game data that call started with, even if
        :meth:`set_game_data` has replaced it since; anywhere else it is the latest loaded.

        Raises:
            RuntimeError: No game data has been loaded.
        """
        active = _ACTIVE_CALL.get()
        data = active[1] if active is not None and active[0] is self else self._data
        if data is None:
            raise RuntimeError("set_game_data(game_data) must be called first")
        return data

    @classmethod
    def _fetch_game_data_from_github(cls, url: str | None = None, expected_sha256: str | None = None) -> dict[str, Any]:
        url = cls._DEFAULT_GAMEDATA_URL if url is None else url
        with_era_tables = cls._fetches_era_tables(url, expected_sha256)
        _warn_legacy_backend()
        try:
            cls._LOGGER.info("Fetching game data from %s", url)
            with httpx.Client(follow_redirects=True, timeout=_GAMEDATA_TIMEOUT) as client:
                payload = cls._download(client, url, expected_sha256).parse()
                era_tables = cls._fetch_era_tables(client) if with_era_tables else {}
        except SwgohComlinkValueError:
            raise
        except Exception as exc:
            cls._LOGGER.exception("Failed to fetch game data from %s", url)
            raise RuntimeError(f"Unable to retrieve game data from {url}") from exc

        return {**era_tables, **cls._normalize_game_data_payload(payload)}

    @staticmethod
    def _download(client: httpx.Client, url: str, expected_sha256: str | None = None) -> _GameDataDownload:
        """Download *url* within the size cap, without parsing it."""
        download = _GameDataDownload(url, expected_sha256)
        with client.stream("GET", url) as response:
            response.raise_for_status()
            for chunk in response.iter_bytes():
                download.feed(chunk)
        return download

    @classmethod
    def _fetch_era_tables(cls, client: httpx.Client) -> dict[str, Any]:
        """Download and build the Era and Overcharge tables, or return none of them if that fails."""
        try:
            return _era_tables({name: cls._download(client, url) for name, url in cls._era_collection_urls().items()})
        except Exception as exc:
            cls._warn_no_era_tables(exc)
            return {}

    @classmethod
    def _fetches_era_tables(cls, url: str, expected_sha256: str | None) -> bool:
        """Whether to fetch the Era and Overcharge collections as well as the game data.

        Only with the default download: another host may not serve them, and a caller who gives a digest
        asks for nothing but the bytes it covers.
        """
        return url == cls._DEFAULT_GAMEDATA_URL and expected_sha256 is None

    @classmethod
    def _era_collection_urls(cls) -> dict[str, str]:
        base = cls._DEFAULT_GAMEDATA_URL.rpartition("/")[0]
        return {name: f"{base}/{name}.json" for name in _ERA_COLLECTIONS}

    @classmethod
    def _warn_no_era_tables(cls, exc: Exception) -> None:
        # Not an error: every other calculation works without these tables.
        cls._LOGGER.warning(
            "Could not load the Era and Overcharge data (%s: %s); Overcharge and Era units cannot be calculated",
            type(exc).__name__,
            exc,
        )

    @staticmethod
    def _normalize_game_data_payload(payload: dict[str, Any]) -> dict[str, Any]:
        if "unitData" in payload:
            return payload
        data = payload.get("data")
        if isinstance(data, dict) and "unitData" in data:
            return data
        StatCalc._LOGGER.error("Unsupported game data payload format")
        raise RuntimeError("Unsupported game data payload format")

    def _get_def_id(self, unit: dict[str, Any] | None) -> str | None:
        if not unit:
            return None
        if unit.get("defId"):
            result: str = str(unit["defId"])
            return result
        definition_id = unit.get("definitionId")
        if definition_id:
            result = str(definition_id).split(":")[0]
            return result
        return None

    @staticmethod
    def _table_get(table: Any, key: Any, default: Any = 0) -> Any:
        if table is None:
            return default
        if isinstance(table, list):
            try:
                idx = int(key)
            except (TypeError, ValueError):
                return default
            if 0 <= idx < len(table):
                return table[idx]
            return default
        # Game data tables are str-keyed by set_game_data; internal stat dicts use str keys too.
        return table.get(str(key), default)

    @staticmethod
    def _add_stat(stats: dict[str, Any], stat_id: Any, value: float) -> None:
        key = str(stat_id)
        stats[key] = stats.get(key, 0) + value

    def _normalize_char(self, char: dict[str, Any]) -> dict[str, Any]:
        if not char.get("defId"):
            normalized = {
                "defId": char["definitionId"].split(":")[0],
                "rarity": char["currentRarity"],
                "level": char["currentLevel"],
                "gear": char["currentTier"],
                "equipped": char.get("equipment", []),
                "equippedStatMod": char.get("equippedStatMod"),
                "relic": char.get("relic"),
                "skills": [{"id": skill["id"], "tier": skill["tier"] + 2} for skill in char.get("skill", [])],
                "purchasedAbilityId": char.get("purchasedAbilityId", []),
            }
        else:
            # Only top-level keys are set below and nested values are only read, so a shallow
            # copy keeps the caller's unit unmodified.
            normalized = dict(char)

        normalized.setdefault("equipped", [])
        normalized.setdefault("skills", [])
        normalized.setdefault("mods", None)
        normalized.setdefault("equippedStatMod", None)
        return normalized

    def _normalize_ship_and_crew(
        self, ship: dict[str, Any], crew: list[dict[str, Any]]
    ) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        if not ship.get("defId"):
            normalized_ship = {
                "defId": ship["definitionId"].split(":")[0],
                "rarity": ship["currentRarity"],
                "level": ship["currentLevel"],
                "skills": [{"id": skill["id"], "tier": skill["tier"] + 2} for skill in ship.get("skill", [])],
            }
            normalized_crew = []
            for c in crew:
                normalized_crew.append(
                    {
                        "defId": c["definitionId"].split(":")[0],
                        "rarity": c["currentRarity"],
                        "level": c["currentLevel"],
                        "gear": c["currentTier"],
                        "equipped": c.get("equipment", []),
                        "equippedStatMod": c.get("equippedStatMod"),
                        "mods": c.get("mods"),
                        "relic": c.get("relic"),
                        "skills": [{"id": s["id"], "tier": s["tier"] + 2} for s in c.get("skill", [])],
                        "purchasedAbilityId": c.get("purchasedAbilityId", []),
                        "gp": c.get("gp"),
                    }
                )
            return normalized_ship, normalized_crew

        # Shallow copies suffice: only top-level keys (defaults, crew "gp") are ever set.
        normalized_ship = dict(ship)
        normalized_ship.setdefault("skills", [])
        normalized_crew = [dict(c) for c in crew]
        for c in normalized_crew:
            c.setdefault("skills", [])
            c.setdefault("equipped", [])
            c.setdefault("mods", None)
            c.setdefault("equippedStatMod", None)
        return normalized_ship, normalized_crew

    def _get_char_raw_stats(self, char: dict[str, Any]) -> dict[str, Any]:
        data = self._tables()
        def_id = char["defId"]
        meta = data.unit_data.get(def_id)
        if meta is None:
            raise KeyError(
                f"Unit '{def_id}' not found in game data. "
                f"The unit may be non-obtainable or missing from the data build."
            )
        gear_lvl = self._table_get(meta["gearLvl"], char["gear"], {})
        stats = {
            "base": dict(gear_lvl.get("stats", {})),
            "growthModifiers": dict(self._table_get(meta["growthModifiers"], char["rarity"], {})),
            "gear": {},
        }

        base = stats["base"]
        gear_agg = stats["gear"]

        # Game data tables are str-keyed all the way down (set_game_data), so their stat ids are
        # used as keys directly.
        gear_data = data.gear_data
        for gear_piece in char.get("equipped", []):
            gear_id = gear_piece.get("equipmentId") if isinstance(gear_piece, dict) else gear_piece
            gear_entry = gear_data.get(str(gear_id))
            if not gear_entry:
                continue
            for stat_id, value in gear_entry.get("stats", {}).items():
                target = base if stat_id in _PRIMARY_ATTRIBUTE_IDS else gear_agg
                target[stat_id] = target.get(stat_id, 0) + value

        relic = char.get("relic")
        if relic and relic.get("currentTier", 0) > 2:
            relic_def = self._table_get(meta.get("relic", []), relic["currentTier"], None)
            if relic_def:
                relic_entry = data.relic_data.get(str(relic_def))
                if relic_entry:
                    for stat_id, value in relic_entry.get("stats", {}).items():
                        base[stat_id] = base.get(stat_id, 0) + value
                    gms = stats["growthModifiers"]
                    for stat_id, value in relic_entry.get("gms", {}).items():
                        gms[stat_id] = gms.get(stat_id, 0) + value

        return stats

    def _get_ship_raw_stats(self, ship: dict[str, Any], crew: list[dict[str, Any]]) -> dict[str, Any]:
        data = self._tables()
        def_id = ship["defId"]
        meta = data.unit_data.get(def_id)
        if meta is None:
            raise KeyError(
                f"Ship '{def_id}' not found in game data. "
                f"The unit may be non-obtainable or missing from the data build."
            )

        if len(crew) != len(meta["crew"]):
            raise ValueError(f"Incorrect number of crew members for ship {ship['defId']}")

        for char in crew:
            if char["defId"] not in meta["crew"]:
                raise ValueError(f"Unit {char['defId']} is not in {ship['defId']}'s crew")

        crew_rating = self._get_crewless_crew_rating(ship) if len(crew) == 0 else self._get_crew_rating(crew)

        stats = {
            "base": dict(meta.get("stats", {})),
            "crew": {},
            "growthModifiers": dict(self._table_get(meta["growthModifiers"], ship["rarity"], {})),
        }

        stat_multiplier = self._table_get(data.cr_tables["shipRarityFactor"], ship["rarity"]) * crew_rating
        for stat_id, stat_value in meta.get("crewStats", {}).items():
            sid = int(stat_id)
            precision = 8 if (sid < 16 or sid == 28) else 0
            stats["crew"][str(stat_id)] = self._floor(stat_value * stat_multiplier, precision)

        return stats

    def _get_crew_rating(self, crew: list[dict[str, Any]]) -> float:
        data = self._tables()
        total_cr: float = 0
        for char in crew:
            total_cr += self._table_get(data.cr_tables["unitLevelCR"], char["level"])
            total_cr += self._table_get(data.cr_tables["crewRarityCR"], char["rarity"])
            total_cr += self._table_get(data.cr_tables["gearLevelCR"], char["gear"])

            piece_cr = self._table_get(data.cr_tables["gearPieceCR"], char["gear"])
            total_cr += piece_cr * len(char.get("equipped", []))

            for skill in char.get("skills", []):
                total_cr += self._get_skill_crew_rating(skill)

            if char.get("mods"):
                for mod in char["mods"]:
                    total_cr += self._table_get(
                        self._table_get(data.cr_tables["modRarityLevelCR"], mod["pips"]),
                        mod["level"],
                    )
            elif char.get("equippedStatMod"):
                for mod in char["equippedStatMod"]:
                    total_cr += self._table_get(
                        self._table_get(
                            data.cr_tables["modRarityLevelCR"],
                            int(mod["definitionId"][1]),
                        ),
                        mod["level"],
                    )

            relic = char.get("relic")
            if relic and relic.get("currentTier", 0) > 2:
                tier = relic["currentTier"]
                total_cr += self._table_get(data.cr_tables["relicTierCR"], tier)
                total_cr += char["level"] * self._table_get(data.cr_tables["relicTierLevelFactor"], tier)

        return total_cr

    def _get_skill_crew_rating(self, skill: dict[str, Any]) -> float:
        data = self._tables()
        value: float = self._table_get(data.cr_tables["abilityLevelCR"], skill["tier"])
        return value

    def _get_crewless_crew_rating(self, ship: dict[str, Any]) -> float:
        data = self._tables()
        return self._floor(
            self._table_get(data.cr_tables["crewRarityCR"], ship["rarity"])
            + 3.5 * self._table_get(data.cr_tables["unitLevelCR"], ship["level"])
            + self._get_crewless_skills_crew_rating(ship.get("skills", []))
        )

    def _get_crewless_skills_crew_rating(self, skills: list[dict[str, Any]]) -> float:
        data = self._tables()
        cr = 0.0
        for skill in skills:
            mult = 0.696 if str(skill["id"]).startswith("hardware") else 2.46
            cr += mult * self._table_get(data.cr_tables["abilityLevelCR"], skill["tier"])
        return cr

    def _calculate_base_stats(self, stats: dict[str, Any], level: int, base_id: str) -> dict[str, Any]:
        data = self._tables()
        base = stats["base"]
        gms = stats["growthModifiers"]
        floor = self._floor
        get = base.get

        # Each line is `base[id] += amount`, written out to avoid a method call per stat.
        base["2"] = get("2", 0) + floor(gms.get("2", 0) * level, 8)
        base["3"] = get("3", 0) + floor(gms.get("3", 0) * level, 8)
        base["4"] = get("4", 0) + floor(gms.get("4", 0) * level, 8)

        ud = data.unit_data[base_id]

        if get("61", 0):
            mms = data.cr_tables.get(ud["masteryModifierID"], {})
            for stat_id, value in mms.items():
                base[stat_id] = get(stat_id, 0) + get("61", 0) * value

        base["1"] = get("1", 0) + get("2", 0) * 18
        base["6"] = get("6", 0) + (floor(get("6", 0) + (get(str(ud["primaryStat"]), 0) * 1.4), 8) - get("6", 0))
        base["7"] = get("7", 0) + (floor(get("7", 0) + (get("4", 0) * 2.4), 8) - get("7", 0))
        base["8"] = get("8", 0) + (floor(get("8", 0) + (get("2", 0) * 0.14) + (get("3", 0) * 0.07), 8) - get("8", 0))
        base["9"] = get("9", 0) + (floor(get("9", 0) + (get("4", 0) * 0.1), 8) - get("9", 0))
        base["14"] = get("14", 0) + (floor(get("14", 0) + (get("3", 0) * 0.4), 8) - get("14", 0))

        base["12"] = get("12", 0) + 24 * 1e8
        base["13"] = get("13", 0) + 24 * 1e8
        base["15"] = get("15", 0) + 0
        base["16"] = get("16", 0) + 150 * 1e6
        base["18"] = get("18", 0) + 15 * 1e6

        return stats

    def _calculate_mod_stats(self, base_stats: dict[str, Any], char: dict[str, Any]) -> dict[str, Any]:
        # Mod definitionId is a 3 digit number, where the first digit is the set id,
        # the second digit is the rarity (pips/dots) and the third digit is the slot (1-6)
        # slot = {1: "Square", 2: "Arrow", 3: "Diamond", 4: "Triangle", 5: "Circle", 6: "Plus/Cross"}
        if not char.get("mods") and not char.get("equippedStatMod"):
            return {}

        set_bonuses: dict[int, dict[str, int]] = {}
        # Keyed by int stat id; converted to the str-keyed mod stats below.
        raw_mod_stats: dict[int, float] = {}

        if char.get("mods"):
            for mod in char["mods"]:
                # A mod without a set still adds its stats; it only counts toward no set bonus.
                if mod.get("set"):
                    set_id = int(mod["set"])
                    if set_id in set_bonuses:
                        set_bonuses[set_id]["count"] += 1
                        if mod.get("level") == 15:
                            set_bonuses[set_id]["maxLevel"] += 1
                    else:
                        set_bonuses[set_id] = {
                            "count": 1,
                            "maxLevel": 1 if mod.get("level") == 15 else 0,
                        }

                if mod.get("stat"):
                    for stat in mod["stat"]:
                        sid, sval = stat
                        key = int(sid)
                        raw_mod_stats[key] = raw_mod_stats.get(key, 0) + self._scale_mod_stat_value(key, sval)
                else:
                    stat = mod.get("primaryStat")
                    secondary = mod.get("secondaryStat", [])
                    i = 0
                    while stat:
                        key = int(stat["unitStat"])
                        raw_mod_stats[key] = raw_mod_stats.get(key, 0) + self._scale_mod_stat_value(key, stat["value"])
                        if i >= len(secondary):
                            break
                        stat = secondary[i]
                        i += 1

        elif char.get("equippedStatMod"):
            for mod in char["equippedStatMod"]:
                set_id = int(mod["definitionId"][0])
                if set_id in set_bonuses:
                    set_bonuses[set_id]["count"] += 1
                    if mod.get("level") == 15:
                        set_bonuses[set_id]["maxLevel"] += 1
                else:
                    set_bonuses[set_id] = {
                        "count": 1,
                        "maxLevel": 1 if mod.get("level") == 15 else 0,
                    }

                stat = mod.get("primaryStat", {}).get("stat")
                secondary = mod.get("secondaryStat", [])
                i = 0
                while stat:
                    key = int(stat["unitStatId"])
                    raw_mod_stats[key] = raw_mod_stats.get(key, 0) + float(stat["unscaledDecimalValue"])
                    if i >= len(secondary):
                        break
                    stat = secondary[i].get("stat")
                    i += 1

        mod_set_data = self._tables().mod_set_data
        for set_id, bonus in set_bonuses.items():
            set_def = self._table_get(mod_set_data, set_id, None)
            if not set_def:
                continue
            multiplier = (bonus["count"] // set_def["count"]) + (bonus["maxLevel"] // set_def["count"])
            key = int(set_def["id"])
            raw_mod_stats[key] = raw_mod_stats.get(key, 0) + (set_def["value"] * multiplier)

        mod_stats: dict[str, float] = {}
        for stat_id, value in raw_mod_stats.items():
            if (targets := _MOD_STAT_SPLITS.get(stat_id)) is not None:
                for target in targets:
                    mod_stats[target] = mod_stats.get(target, 0) + value
            elif (targets := _MOD_STAT_PERCENT_OF_BASE.get(stat_id)) is not None:
                for target in targets:
                    current = mod_stats.get(target, 0)
                    increase = self._floor(current + (base_stats.get(target, 0) * 1e-8 * value), 8) - current
                    mod_stats[target] = current + increase
            else:
                key = str(stat_id)
                mod_stats[key] = mod_stats.get(key, 0) + value

        return mod_stats

    @staticmethod
    def _scale_mod_stat_value(stat_id: int, value: float) -> float:
        if int(stat_id) in {1, 5, 28, 41, 42}:
            return value * 1e8
        return value * 1e6

    def _format_stats(self, stats: dict[str, Any], level: int) -> dict[str, Any]:
        scale = 1e-8

        # Each loop only replaces values of existing keys, so it can iterate the dict itself.
        mods = stats.get("mods")
        if mods:
            for stat_id, value in mods.items():
                mods[stat_id] = round(value)

        if scale != 1:
            for table in (stats["base"], stats.get("gear", {}), stats.get("crew", {}), stats["growthModifiers"]):
                for stat_id, value in table.items():
                    table[stat_id] = value * scale
            if mods:
                for stat_id, value in mods.items():
                    mods[stat_id] = value * scale
            for bucket in _SIDE_BUCKETS:
                if side := stats.get(bucket):
                    for stat_id, value in side.items():
                        side[stat_id] = value * scale

        if self._FIXED_PERCENT_VALS or self._FIXED_GAME_STYLE:
            percent_scale = scale * 1e8
            is_ship = "crew" in stats

            def crit(val: float) -> float:
                return self._convert_flat_crit_to_percent(val, percent_scale)

            def defense(val: float) -> float:
                return self._convert_flat_def_to_percent(val, level, percent_scale, is_ship)

            def accuracy(val: float) -> float:
                return self._convert_flat_acc_to_percent(val, percent_scale)

            def crit_avoidance(val: float) -> float:
                return self._convert_flat_crit_avoid_to_percent(val, percent_scale)

            self._convert_percent(
                stats,
                (
                    ("14", crit),
                    ("15", crit),
                    ("8", defense),
                    ("9", defense),
                    ("37", accuracy),
                    ("38", accuracy),
                    ("12", accuracy),
                    ("13", accuracy),
                    ("39", crit_avoidance),
                    ("40", crit_avoidance),
                ),
            )

        if self._FIXED_GAME_STYLE:
            final: dict[str, Any] = {}
            gs_stats: dict[str, Any] = {"final": final}
            base = stats["base"]

            # Stat ids in first-seen order: a dict is an insertion-ordered set with O(1) lookups.
            stat_ids = dict.fromkeys(base)

            if "gear" in stats:
                gear = stats["gear"]
                stat_ids |= dict.fromkeys(gear)
                mod_values: dict[str, Any] = {}
                if "mods" in stats:
                    mod_values = stats["mods"] or {}
                    stat_ids |= dict.fromkeys(stats["mods"])
                    gs_stats["mods"] = stats["mods"]
                for bucket in _SIDE_BUCKETS:
                    if bucket not in stats:
                        continue
                    # Kept beside final, never summed into it, and keyed the way final is so the
                    # two can be added stat by stat.
                    side_values: dict[str, Any] = {}
                    for stat_id, value in stats[bucket].items():
                        key = _FLAT_STAT_IDS.get(stat_id, stat_id)
                        side_values[key] = side_values.get(key, 0) + value
                    gs_stats[bucket] = side_values

                for stat_id in stat_ids:
                    key = _FLAT_STAT_IDS.get(stat_id, stat_id)
                    final[key] = final.get(key, 0) + (
                        base.get(stat_id, 0) + gear.get(stat_id, 0) + mod_values.get(stat_id, 0)
                    )
            else:
                crew = stats.get("crew", {})
                stat_ids |= dict.fromkeys(crew)
                gs_stats["crew"] = crew

                for stat_id in stat_ids:
                    final[stat_id] = base.get(stat_id, 0) + crew.get(stat_id, 0)

            stats = gs_stats

        return stats

    def _rename_stats(self, stats: dict[str, Any], lang: str = "eng_us") -> dict[str, Any]:
        name_map = self.STATS_NAME_MAP
        rn_stats = {}
        for stat_type, stat_values in stats.items():
            if not isinstance(stat_values, dict):
                rn_stats[stat_type] = stat_values
                continue
            rn_stats[stat_type] = {
                name_map.get(stat_id, _NO_STAT_INFO).get("name", stat_id): value
                for stat_id, value in stat_values.items()
            }
        self._LOGGER.debug("Done renaming stats")
        return rn_stats

    @staticmethod
    def _convert_percent(stats: dict[str, Any], conversions: Iterable[tuple[str, Callable[[float], float]]]) -> None:
        """Convert each flat stat to a percent with its converter, in order.

        The base value becomes the percent of the base flat value. A ship's crew value, or a
        character's gear and then mods value, becomes the percent it adds on top of the values
        before it. The datacron and Overcharge values each become the percent they add on top
        of all of those, so ``final + datacron`` and ``final + overcharge`` are each the
        converted value of their whole flat total.
        """
        # The stat dicts are only updated in place, so they are looked up once for all conversions.
        base = stats["base"]
        is_ship = "crew" in stats
        crew = stats.get("crew")
        gear = stats.get("gear")
        mods = stats.get("mods")
        sides = [side for bucket in _SIDE_BUCKETS if (side := stats.get(bucket))]
        for sid, convert_func in conversions:
            flat = base.get(sid, 0)
            percent = convert_func(flat)
            base[sid] = percent
            last = percent

            if is_ship:
                if crew and (crew_value := crew.get(sid, 0)):
                    flat = flat + crew_value
                    crew[sid] = convert_func(flat) - last
                continue
            if gear and (gear_value := gear.get(sid, 0)):
                flat = flat + gear_value
                percent = convert_func(flat)
                gear[sid] = percent - last
                last = percent
            if mods and (mod_value := mods.get(sid, 0)):
                flat = flat + mod_value
                percent = convert_func(flat)
                mods[sid] = percent - last
                last = percent
            for side in sides:
                if side_value := side.get(sid, 0):
                    side[sid] = convert_func(flat + side_value) - last

    def _calc_char_gp(self, char: dict[str, Any]) -> int:
        data = self._tables()
        gp = self._table_get(data.gp_tables["unitLevelGP"], char["level"])
        gp += self._table_get(data.gp_tables["unitRarityGP"], char["rarity"])
        gp += self._table_get(data.gp_tables["gearLevelGP"], char["gear"])

        piece_gp = self._table_get(data.gp_tables["gearPieceGP"], char["gear"])
        gp += sum(self._table_get(piece_gp, slot) for slot in self._resolve_gear_slots(char) if slot is not None)

        for skill in char.get("skills", []):
            gp += self._get_skill_gp(char["defId"], skill)

        if char.get("purchasedAbilityId"):
            gp += len(char["purchasedAbilityId"]) * self._table_get(data.gp_tables["abilitySpecialGP"], "ultimate")

        mod_keys: list[tuple[Any, Any, Any]] = []
        if char.get("mods"):
            mod_keys = [(mod["pips"], mod["level"], mod["tier"]) for mod in char["mods"]]
        elif char.get("equippedStatMod"):
            mod_keys = [(int(mod["definitionId"][1]), mod["level"], mod["tier"]) for mod in char["equippedStatMod"]]
        for key in mod_keys:
            mod_gp = data.mod_gp_index.get(key)
            if mod_gp is None:
                pips, level, tier = key
                mod_gp = self._table_get(
                    self._table_get(self._table_get(data.gp_tables["modRarityLevelTierGP"], pips), level), tier
                )
            gp += mod_gp

        relic = char.get("relic")
        if relic and relic.get("currentTier", 0) > 2:
            tier = relic["currentTier"]
            gp += self._table_get(data.gp_tables["relicTierGP"], tier)
            gp += char["level"] * self._table_get(data.gp_tables["relicTierLevelFactor"], tier)

        return int(self._floor(gp * 1.5))

    def _resolve_gear_slots(self, char: dict[str, Any]) -> list[Any]:
        """Return the 0-based `gearPieceGP` slot for each equipped piece.

        Comlink equipment entries carry a `slot`. Entries without one (bare gear IDs, or the
        legacy dict roster's `{"equipmentId": ...}`) are matched against the unit's gear set
        for its current tier, taking the first unclaimed matching slot so duplicate pieces
        map to distinct slots. Unmatched pieces resolve to None and add no GP.
        """
        pieces = char.get("equipped", [])
        slots = [piece.get("slot") if isinstance(piece, dict) else None for piece in pieces]
        if None not in slots:
            return slots

        unit_data = self._tables().unit_data
        gear_set = [
            str(g) for g in self._table_get(unit_data[char["defId"]]["gearLvl"], char["gear"], {}).get("gear", [])
        ]
        claimed = {int(slot) for slot in slots if slot is not None}
        for idx, piece in enumerate(pieces):
            if slots[idx] is not None:
                continue
            gear_id = str(piece.get("equipmentId") if isinstance(piece, dict) else piece)
            slot = next((i for i, g in enumerate(gear_set) if g == gear_id and i not in claimed), None)
            if slot is None:
                self._LOGGER.warning(
                    "Gear %s not found in %s's gear tier %s set; no GP added", gear_id, char["defId"], char["gear"]
                )
                continue
            claimed.add(slot)
            slots[idx] = slot
        return slots

    def _get_skill_gp(self, unit_id: str, skill: dict[str, Any]) -> float:
        data = self._tables()
        skill_id = skill["id"]
        tier = skill.get("tier")
        # Only int tiers are memoized: the tables are read with str(tier), and 8 and 8.0 are one
        # dict key but two different table keys.
        memo_key = (unit_id, skill_id, tier) if type(tier) is int else None
        if memo_key is not None and (memoized := data.skill_gp_memo.get(memo_key)) is not None:
            return memoized

        skill_def = data.skill_def(unit_id, skill_id)
        if not skill_def:
            gp_value: float = 0
        elif power_override := self._table_get(skill_def.get("powerOverrideTags", {}), skill["tier"], None):
            gp_value = self._table_get(data.gp_tables["abilitySpecialGP"], power_override)
        else:
            gp_value = self._table_get(data.gp_tables["abilityLevelGP"], skill["tier"], 0)

        if memo_key is not None:
            data.skill_gp_memo[memo_key] = gp_value
        return gp_value

    def _find_skill_def(self, unit_id: str, skill_id: Any) -> dict[str, Any] | None:
        """Return the unit's first skill definition with *skill_id*, or None.

        Raises:
            KeyError: *unit_id* is not in the game data, or its entry has no skill list.
        """
        return self._tables().skill_def(unit_id, skill_id)

    def _calc_ship_gp(self, ship: dict[str, Any], crew: list[dict[str, Any]] | None = None) -> int:
        data = self._tables()
        if crew is None:
            crew = []

        expected = data.unit_data[ship["defId"]]["crew"]
        if len(crew) != len(expected):
            raise ValueError(f"Incorrect number of crew members for ship {ship['defId']}")

        for char in crew:
            if char["defId"] not in expected:
                raise ValueError(f"Unit {char['defId']} is not in {ship['defId']}'s crew")

        if len(crew) == 0:
            gps = self._get_crewless_skills_gp(ship["defId"], ship.get("skills", []))
            gps["level"] = self._table_get(data.gp_tables["unitLevelGP"], ship["level"])
            gp = (gps["level"] * 3.5 + gps["ability"] * 5.74 + gps["reinforcement"] * 1.61) * self._table_get(
                data.gp_tables["shipRarityFactor"], ship["rarity"]
            )
            gp += gps["level"] + gps["ability"] + gps["reinforcement"]
        else:
            gp = sum(c["gp"] for c in crew)
            gp *= self._table_get(data.gp_tables["shipRarityFactor"], ship["rarity"]) * self._table_get(
                data.gp_tables["crewSizeFactor"], len(crew)
            )
            gp += self._table_get(data.gp_tables["unitLevelGP"], ship["level"])
            for skill in ship.get("skills", []):
                gp += self._get_skill_gp(ship["defId"], skill)

        return int(self._floor(gp * 1.5))

    def _get_crewless_skills_gp(self, unit_id: str, skills: list[dict[str, Any]]) -> dict[str, float]:
        data = self._tables()
        ability = 0.0
        reinforcement = 0.0

        for skill in skills:
            skill_def = data.skill_def(unit_id, skill["id"])
            if not skill_def:
                continue
            o_tag = self._table_get(skill_def.get("powerOverrideTags", {}), skill["tier"], None)
            if o_tag and str(o_tag).startswith("reinforcement"):
                reinforcement += self._table_get(data.gp_tables["abilitySpecialGP"], o_tag)
            else:
                ability += (
                    self._table_get(data.gp_tables["abilitySpecialGP"], o_tag)
                    if o_tag
                    else self._table_get(data.gp_tables["abilityLevelGP"], skill["tier"])
                )

        return {"ability": ability, "reinforcement": reinforcement}

    @staticmethod
    def _floor(value: float, digits: int = 0) -> float:
        factor = _POWERS_OF_TEN[digits] if 0 <= digits < len(_POWERS_OF_TEN) else 10**digits
        result: float = math.floor(value / factor) * factor
        return result

    @staticmethod
    def _convert_flat_def_to_percent(
        value: float,
        level: int = 85,
        scale: float = 1,
        is_ship: bool = False,
    ) -> float:
        val = value / scale
        level_effect = 300 + level * 5 if is_ship else level * 7.5
        return (val / (level_effect + val)) * scale

    @staticmethod
    def _convert_flat_crit_to_percent(value: float, scale: float = 1) -> float:
        val = value / scale
        return (val / 2400 + 0.1) * scale

    @staticmethod
    def _convert_flat_acc_to_percent(value: float, scale: float = 1) -> float:
        val = value / scale
        return (val / 1200) * scale

    @staticmethod
    def _convert_flat_crit_avoid_to_percent(value: float, scale: float = 1) -> float:
        val = value / scale
        return (val / 2400) * scale
