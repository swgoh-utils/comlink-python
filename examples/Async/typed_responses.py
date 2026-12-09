"""
typed_responses.py
Three ways to work with a typed response, using the async client. They are shown on get_player()
and get_guild(), then on two of the other methods that have a response class.

  1. The default call. It still returns a plain dictionary, but the dictionary is annotated with the
     types in `swgoh_comlink.wire`, so an editor completes the keys and a type checker catches a
     misspelled one.
  2. decode_as=<a generated model>. The response is decoded into the classes in
     `swgoh_comlink.models`, which are read with attributes instead of keys.
  3. decode_as=<your own type>. Only the fields you declare are built, which is the fastest option
     when you need a few values from a large response.

Options 2 and 3 need the optional msgspec dependency:

    pip install "swgoh_comlink[msgspec]"
"""

import asyncio
from collections import Counter

import msgspec

from swgoh_comlink import SwgohComlinkAsync, models, wire
from swgoh_comlink.helpers import convert_relic_tier

# CONFIGURATION
# Change this to any valid ally code
ALLY_CODE = 314927874

GALACTIC_POWER = "STAT_GALACTIC_POWER_ACQUIRED_NAME"


def galactic_power(profile: wire.PlayerProfile) -> int:
    """Read a player's galactic power from their profile statistics."""
    # Large numbers arrive as strings, so `value` is typed `str` and needs int().
    return next((int(stat["value"]) for stat in profile["profileStat"] if stat["nameKey"] == GALACTIC_POWER), 0)


# A type of your own for option 3. `rename="camel"` maps the snake_case
# attributes to the camelCase keys the service uses. Any type msgspec can
# decode into works: a Struct, a dataclass or a TypedDict.


class RosterEntry(msgspec.Struct, rename="camel"):
    definition_id: str
    current_level: int = 0


class Roster(msgspec.Struct, rename="camel"):
    name: str
    roster_unit: list[RosterEntry]


async def main() -> None:
    async with SwgohComlinkAsync() as comlink:
        # ── 1. The default: a plain dictionary, with types ────────────────
        #
        # Nothing changes at runtime: `player` is the same dictionary the
        # library has always returned. What is new is that a type checker
        # knows its shape, so your own functions (galactic_power above) can
        # name the part of the response they work on.

        player = await comlink.get_player(allycode=ALLY_CODE)

        print("=== 1. The default dictionary ===")
        print(f"  {player['name']} — GP {galactic_power(player):,}, {len(player['rosterUnit'])} units")

        # The types describe the default response. With enums=True the service
        # sends names such as "SEVEN_STAR" where the types say `int`, so that
        # call is annotated as a plain `dict[str, Any]` instead.

        # ── 2 and 3. decode_as ────────────────────────────────────────────
        #
        # `swgoh_comlink.models` has one class for every object in the
        # response. The attribute names are the response keys in snake_case:
        # `rosterUnit` becomes `roster_unit`. Pass the class itself, not its
        # name in quotes.
        #
        # The two requests are independent, so they are sent together. Each
        # call returns the type it was given: `typed` is a
        # models.PlayerProfile and `roster` is a Roster.

        async with asyncio.TaskGroup() as tg:
            typed_task = tg.create_task(comlink.get_player(allycode=ALLY_CODE, decode_as=models.PlayerProfile))
            roster_task = tg.create_task(comlink.get_player(allycode=ALLY_CODE, decode_as=Roster))
        typed, roster = typed_task.result(), roster_task.result()

        # An object the service left unset is None (a ship has no relic), and
        # a key missing from the response takes a default: "" for text, 0 for
        # a number, [] for a list.
        relic_levels = Counter(convert_relic_tier(unit.relic.current_tier) for unit in typed.roster_unit if unit.relic)
        unlocked_skills = sum(len(unit.skill) for unit in typed.roster_unit)

        print("\n=== 2. decode_as=models.PlayerProfile ===")
        print(f"  {typed.name} — level {typed.level}, guild {typed.guild_name or 'none'}")
        print(f"  {unlocked_skills} unlocked skills across {len(typed.roster_unit)} units")
        for level in ("10", "9", "8", "7"):
            print(f"  relic {level:>2}: {relic_levels[level]} units")

        # A model converts to a dictionary with the service's keys. It has every key the
        # class declares, so a key the response left out comes back with its default:
        first_unit = typed.roster_unit[0]
        print(f"  first unit's relic as a dictionary: {msgspec.to_builtins(first_unit.relic)}")

        # A full player profile is several megabytes. `Roster` declares three
        # fields, so everything else in the response is skipped without being
        # built, which is faster than decoding all of it.
        below_max = [entry.definition_id.split(":")[0] for entry in roster.roster_unit if entry.current_level < 85]

        print("\n=== 3. decode_as=Roster (your own type) ===")
        print(f"  {roster.name}: {len(below_max)} of {len(roster.roster_unit)} units are below level 85")

        # ── A guild works the same way ────────────────────────────────────

        if typed.guild_id:
            # Member names and galactic power are only sent with
            # include_recent_guild_activity_info=True.
            guild = await comlink.get_guild(
                typed.guild_id, include_recent_guild_activity_info=True, decode_as=models.Guild
            )
            strongest = sorted(guild.member, key=lambda member: int(member.galactic_power), reverse=True)[:5]

            print("\n=== A guild, decoded into models.Guild ===")
            if guild.profile:
                print(f"  {guild.profile.name}: {guild.profile.member_count} members")
            for member in strongest:
                print(f"  {member.player_name:<24} GP {int(member.galactic_power):>12,}")

        # ── Every method with a response class works the same way ─────────────────
        #
        # Each one returns a typed dictionary by default, and a model or your own
        # type with decode_as. The Typed Responses guide lists the class for each
        # method. Here the arena profile is read as a model, and the events as the
        # default typed dictionary (a wire.Events).

        arena = await comlink.get_player_arena(allycode=ALLY_CODE, decode_as=models.PlayerArenaProfile)
        events = await comlink.get_events()

        print("\n=== Other methods: get_player_arena() and get_events() ===")
        for profile in arena.pvp_profile:
            print(f"  {arena.name}: arena tab {profile.tab}, rank {profile.rank}")
        print(f"  {len(events['gameEvent'])} events")
        for event in events["gameEvent"][:3]:
            print(f"  {event['id']}")


asyncio.run(main())
