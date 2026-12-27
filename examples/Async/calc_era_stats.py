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
  3. Reading Overcharge from `calc_player_stats`, beside the rest of the roster
  4. Telling a loaned unit from the player's roster copy of the same character

Each `acalc_*` method runs the matching `calc_*` method in a worker thread, so the
event loop keeps running.

Needs a running Comlink service, 4.6.0 or later: the game data must be built from it
with GameDataBuilder, as the gameData.json that StatCalc downloads from GitHub by
default has no Era or Overcharge tables.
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
        in_battle = {
            name: stats["final"].get(name, 0) + stats["overcharge"].get(name, 0)
            for name in stats["final"] | stats["overcharge"]
        }
        added = ", ".join(f"{name} +{value:g}" for name, value in sorted(stats["overcharge"].items()))
        print(f"  {unit['defId']:<22} Speed {stats['final']['Speed']:.0f} -> {in_battle['Speed']:.0f}  ({added})")

    # ── Example 3: Overcharge in the player's roster ───────────────────────────
    #
    # `calc_player_stats` calculates the whole roster and adds an `overcharge` bucket
    # to the player's own Era units. Loaned units are not in the roster.

    print("\n=== Example 3: Overcharge in the roster ===")
    calculated = await calc.acalc_player_stats(player)
    for unit in calculated["rosterUnit"]:
        if overcharge := unit.get("stats", {}).get("overcharge"):
            print(f"  {unit['definitionId'].split(':')[0]}: {overcharge}")

    # ── Example 4: loaned units are not roster copies ──────────────────────────
    #
    # A loaned unit shares only its name with the copy the player may own. The game
    # builds it at the loaned units' Era level, without the player's gear or mods, so
    # never add its Overcharge to the roster copy's stats.

    print("\n=== Example 4: loaned unit or roster copy ===")
    roster = {unit["definitionId"].split(":")[0]: unit for unit in calculated["rosterUnit"]}
    for unit in era_units:
        if not unit["loaned"]:
            continue
        speed = unit["stats"]["final"]["Speed"]
        boosted = speed + unit["stats"]["overcharge"].get("Speed", 0)
        copy = roster.get(unit["defId"])
        owned = f"{copy['stats']['final']['Speed']:.0f} with mods" if copy else "not owned"
        print(f"  {unit['defId']:<22} loaned: Speed {speed:.0f} -> {boosted:.0f}   roster copy: {owned}")


asyncio.run(main())
