"""Overcharge stat resolution.

Pure computation: no instance state and no I/O. Overcharge raises an Era unit's stats in
the game modes that apply it (Era Arena and the Coliseum), where mods and datacrons do
not apply. A unit's Overcharge is a level in each of a few stat groups; each level adds
the stats of the tier it falls in.

Values are in unscaled space throughout: raw game-data fixed point, where ``1e8``
represents ``1.0``. Callers scale for display afterwards.
"""

from __future__ import annotations

import logging
from collections.abc import Mapping
from typing import Any

from ._datacron import _expand

__all__ = ["resolve_overcharge_stats"]

_LOGGER = logging.getLogger(__name__)


def resolve_overcharge_stats(
    status: Mapping[str, Any],
    stat_groups: Mapping[str, Mapping[str, Any]],
    base_stats: Mapping[str, float],
) -> dict[str, float]:
    """Resolve one unit's Overcharge contribution.

    Args:
        status: The unit's entry in a player's ``eraUnitStatus`` or ``loanedEraUnitStatus``,
            whose ``statGroupStatus`` lists ``{id, level}`` per stat group.
        stat_groups: The game data's ``overchargeData``: per stat group, its ``tiers`` (stats
            per level) and ``tierLevels`` (levels each tier holds).
        base_stats: The unit's base stats in unscaled space, the ones mod percentages
            resolve against: gear counts only through the primary attributes it adds.
            In-game readings show the rest of the gear's stats are not part of them.

    Returns:
        Per-stat contributions keyed by stat id, in unscaled space. Empty when the unit has
        no Overcharge levels. A stat group the game data does not know is skipped with a
        warning.
    """
    totals: dict[int, float] = {}
    for entry in status.get("statGroupStatus") or ():
        level = int(entry.get("level") or 0)
        if level <= 0:
            continue
        group = stat_groups.get(entry.get("id", ""))
        if group is None:
            _LOGGER.warning("Overcharge stat group %r is not in the game data; skipped", entry.get("id"))
            continue
        for tier_levels, stats in zip(group["tierLevels"], group["tiers"], strict=False):
            levels_here = min(level, int(tier_levels))
            for stat_id, value in stats.items():
                key = int(stat_id)
                totals[key] = totals.get(key, 0.0) + levels_here * float(value)
            level -= levels_here
            if level <= 0:
                break
    # Percent stats apply to base alone and are floored to whole units, as the mod path does.
    return _expand(totals, dict(base_stats))
