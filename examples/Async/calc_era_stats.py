"""
calc_era_stats.py
A player's Era units as they fight in Era Arena and the Coliseum, with async
StatCalcAsync support.

Those modes field the player's own Era units and the Era's loaned units, add each
unit's Overcharge, and apply no mods or datacrons. `calc_era_stats` builds every one
of them and keeps what Overcharge adds in its own `overcharge` bucket, beside `final`.

Demonstrates:
  1. Calculating every Era unit of a player's current Era
  2. Combining `final` and `overcharge` to get in-battle stats
  3. Adding one unit's Overcharge with `calc_char_stats`

Each `acalc_*` method runs the matching `calc_*` method in a worker thread, so the
event loop keeps running.

Needs a running Comlink service, 4.6.0 or later: the game data must be built from it
with GameDataBuilder, as the static GitHub game data has no Era or Overcharge tables.
"""

import asyncio

from swgoh_comlink import GameDataBuilderAsync, StatCalcAsync, SwgohComlinkAsync
from swgoh_comlink.wire import PlayerProfile


async def main() -> None:
    async with SwgohComlinkAsync() as comlink:
        game_data = await GameDataBuilderAsync(comlink).build()
        player = await comlink.get_player(allycode=314927874)
    async with StatCalcAsync(game_data=game_data) as calc:
        await show(calc, player)


async def show(calc: StatCalcAsync, player: PlayerProfile) -> None:
    # ── Example 1: every Era unit ─────────────────────────────────────────────
    #
    # The player's own Era units come first, then the loaned ones, which are built
    # from the Era level the player's loaned units share.

    era_units = await calc.acalc_era_stats(player)

    print(f"=== Example 1: {len(era_units)} units in {player['eraStatusId']} ===")
    for unit in era_units:
        kind = "loaned" if unit["loaned"] else "own"
        print(
            f"  {unit['defId']:<22} {kind:<7} Era level {unit['eraLevel']!s:<4} level {unit['level']:<3} gear {unit['gear']}"
        )

    # ── Example 2: final + overcharge ─────────────────────────────────────────
    #
    # `final` is the unit without mods; `overcharge` holds what Overcharge adds.
    # Their sum is the unit in battle.

    print("\n=== Example 2: Overcharged units ===")
    for unit in era_units:
        stats = unit["stats"]
        if not stats["overcharge"]:
            continue
        in_battle = {name: value + stats["overcharge"].get(name, 0) for name, value in stats["final"].items()}
        added = ", ".join(f"{name} +{value:g}" for name, value in sorted(stats["overcharge"].items()))
        print(f"  {unit['defId']:<22} Speed {stats['final']['Speed']:.0f} -> {in_battle['Speed']:.0f}  ({added})")

    # ── Example 3: one unit ───────────────────────────────────────────────────
    #
    # Pass a unit's entry from `eraUnitStatus` or `loanedEraUnitStatus` as `overcharge`.
    # It cannot be combined with a datacron, which those modes do not apply.

    print("\n=== Example 3: one unit ===")
    own = {unit["definitionId"].split(":")[0]: unit for unit in player["rosterUnit"]}
    for status in player.get("eraUnitStatus") or []:
        if (unit := own.get(status["unitBaseId"])) is None:
            continue
        calculated = await calc.acalc_char_stats(unit, overcharge=status)
        print(f"  {status['unitBaseId']}: {calculated['stats']['overcharge']}")
        break


asyncio.run(main())
