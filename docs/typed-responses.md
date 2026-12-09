# Typed Responses

Every client method returns the plain dictionary that Comlink's JSON decodes to. That has not
changed. This page covers the ways to put types on a response:

| You want | Use | Needs |
|----------|-----|-------|
| Key completion and type checking on the dictionary you already get | The default return value of every method that has a response class, described by `swgoh_comlink.wire` | Nothing |
| Objects with attributes instead of keys | `decode_as=` with a class from `swgoh_comlink.models` | The `msgspec` extra |
| A few fields out of a large response, quickly | `decode_as=` with a type of your own | The `msgspec` extra |

For the reasons to use each one and what it costs, see
[Why Switch to Typed Responses?](why-typed-responses.md)

`SwgohComlink` and `SwgohComlinkAsync` behave the same way; the async client needs `await`.
Runnable versions of the code on this page are in
[`examples/Sync/typed_responses.py`](https://github.com/swgoh-utils/comlink-python/blob/main/examples/Sync/typed_responses.py)
and
[`examples/Async/typed_responses.py`](https://github.com/swgoh-utils/comlink-python/blob/main/examples/Async/typed_responses.py).

## Installing

The typed dictionaries are part of the library and add no dependency. `decode_as` uses
[msgspec](https://jcristharif.com/msgspec/), which is optional:

```bash
# Add to a uv-managed project
uv add "swgoh_comlink[msgspec]"

# Or install with pip
pip install "swgoh_comlink[msgspec]"
```

Without it, a call that passes `decode_as` raises `ImportError` before any request is sent.
Calls that do not pass `decode_as` never import msgspec.

## Which methods have typed responses

Eleven methods have a response class. Each class exists twice under one name: as a
`TypedDict` in `swgoh_comlink.wire` and as a model in `swgoh_comlink.models`.

| Method | Class |
|--------|-------|
| `get_player()` | `PlayerProfile` |
| `get_player_arena()` | `PlayerArenaProfile` |
| `get_guild()` | `Guild` |
| `get_guilds_by_name()`, `get_guilds_by_criteria()` | `GuildSearchResults` |
| `get_leaderboard()` | `LeaderboardResponse` |
| `get_guild_leaderboard()` | `GuildLeaderboardResponse` |
| `get_events()` | `Events` |
| `get_game_metadata()` | `GameMetadata` |
| `get_game_data()` | `GameData` |
| `get_segmented_content()` | `SegmentedContentResponse` |

Every method in the table returns a dictionary described by its `wire` class, and takes its
`models` class or a type of your own as `decode_as`. The older names of these methods, such
as `get_arena()` and `get_metadata()`, behave the same way.

`get_localization()`, `get_enums()` and `get_unit_stats()` have no class but take
`decode_as`; see [Methods without a generated model](#methods-without-a-generated-model).
`get_name_spaces()`, `get_livez()`, `get_readyz()` and `get_latest_game_data_version()`
have no typed form.

## Typed dictionaries

Each method in [the table](#which-methods-have-typed-responses) is annotated as returning its
`wire` class: `get_player()` returns a `wire.PlayerProfile`, `get_events()` a `wire.Events`,
`get_game_data()` a `wire.GameData`. These are `TypedDict`s: at runtime the value is the same
`dict` as before, and a type checker or editor now knows its keys and the type of each value.

```python
from swgoh_comlink import SwgohComlink, wire


def seven_star_count(player: wire.PlayerProfile) -> int:
    return sum(unit["currentRarity"] == 7 for unit in player["rosterUnit"])


with SwgohComlink() as comlink:
    player = comlink.get_player(allycode=245866537)
    print(player["name"], seven_star_count(player))
```

Every other method in the table works the same way:

```python
from swgoh_comlink import SwgohComlink, wire


def event_ids(events: wire.Events) -> list[str]:
    return [event["id"] for event in events["gameEvent"]]


with SwgohComlink() as comlink:
    print(event_ids(comlink.get_events()))
    arena = comlink.get_player_arena(allycode=245866537)
    metadata = comlink.get_game_metadata()

print(arena["name"], metadata["latestGamedataVersion"])
for profile in arena["pvpProfile"]:
    print(profile["tab"], profile["rank"])
```

The keys are the ones Comlink sends, for the Comlink version the types were generated from;
[Where the types come from](#where-the-types-come-from) says what an older one leaves out.
Three things about the values are worth knowing:

- **A 64-bit integer is a `str`.** Comlink sends values such as `allyCode`, `galacticPower`
  and timestamps as JSON strings, so they are typed `str` and need `int()`.
- **An enum is an `int`.** `currentRarity` is `7`, not `"SEVEN_STAR"`.
- **A nested object can be `None`.** Comlink sends `null` for an object that is not set: a
  ship's `relic`, for example. Lists are never `None`; an empty one is `[]`.

Two kinds of call are not described by the types, and are annotated as a plain dictionary:

- **`enums=True`**, on any method. Comlink then sends each enum's name instead of its number.
- **`get_game_data(strip_empty=True)`**. It removes the collections that came back empty,
  and `wire.GameData` declares every collection.

### Checking a dictionary as it is decoded

The typed dictionary a method returns is not checked: the annotation describes what Comlink
sends. To have the response checked against it, pass the `wire` class as `decode_as`. This
needs the `msgspec` extra:

```python
from swgoh_comlink import SwgohComlink, wire

with SwgohComlink() as comlink:
    events = comlink.get_events(decode_as=wire.Events)

print(len(events["gameEvent"]))
```

The value is still a plain `dict`, typed as before. The difference is what happens to a
response that does not match:

- A key the class declares must be in the response. A missing one raises
  `SwgohComlinkDecodeError`.
- A key the class does not declare is left out of the dictionary.
- A value of the wrong type raises `SwgohComlinkDecodeError`.

A [generated model](#decode_as-with-a-generated-model) is more forgiving: it uses a default
for a key the response leaves out.

### Checking your code with a type checker

The package ships its annotations, so a type checker reads them from the installed package
and checks code you have already written. The samples here use
[ty](https://docs.astral.sh/ty/); mypy and pyright read the same annotations. From the root
of your project:

```bash
uv add --dev ty
uv run ty check
```

ty looks for `swgoh_comlink` in the project's virtual environment. If yours is somewhere
else, pass its path with `--python`. The command exits with an error status when it reports
an error, so it can run in CI. `--output-format concise` prints one line per report.

Take this file, written before the responses were typed. It misspells `rosterUnit` three
times and `currentTier` once, and reads into two objects that can be `None`:

```python
import json
from typing import Any

from swgoh_comlink import SwgohComlink


def unit_count(profile: dict[str, Any]) -> int:
    return len(profile["rosterUnits"])


def relic_tiers(profile):
    return [unit["relic"]["currentTeir"] for unit in profile["rosterUnit"]]


with SwgohComlink() as comlink:
    player = comlink.get_player(allycode=245866537)
    guild = comlink.get_guild(guild_id=player["guildId"])

print(player["rosterUnits"])
print(guild["profile"]["name"])
print(unit_count(player), relic_tiers(player))

with open("player.json") as file:
    cached = json.load(file)
print(cached["rosterUnits"])
```

With no changes, ty reports three things:

```text
report.py:19:14: error[invalid-typed-dict-key] Unknown key "rosterUnits" for TypedDict `PlayerProfile` - did you mean "rosterUnit"?
report.py:20:7: error[not-subscriptable] Cannot subscript object of type `None` with no `__getitem__` method
report.py:21:18: error[invalid-argument-type] Argument to function `unit_count` is incorrect: Expected `dict[str, Any]`, found `PlayerProfile`
```

The first two are mistakes in code that uses a response directly. The third is not a
mistake at runtime: it marks a function whose annotation hides the response's type. The
other mistakes are not reported, because the types do not reach them:

| Code | Checked? | To have it checked |
|------|----------|--------------------|
| A value used directly from one of the [eleven methods](#which-methods-have-typed-responses) | Yes | Nothing |
| The body of a function whose parameter has no annotation | No | Annotate the parameter with the `wire` class |
| The body of a function whose parameter is annotated `dict[str, Any]` | No, and each call that passes a response is reported | Annotate the parameter with the `wire` class |
| A response read back from a file, a cache or a database, such as with `json.load()` | No | Annotate the variable with the `wire` class |
| The result of a call with `enums=True`, or of `get_game_data(strip_empty=True)` | No | Nothing describes these. Check the code against a call without the argument |

So fix the first reports, then name the `wire` class in each place the response is handed
on:

```diff
-from typing import Any
-
-from swgoh_comlink import SwgohComlink
+from swgoh_comlink import SwgohComlink, wire

-def unit_count(profile: dict[str, Any]) -> int:
+def unit_count(profile: wire.PlayerProfile) -> int:

-def relic_tiers(profile):
+def relic_tiers(profile: wire.PlayerProfile) -> list[int]:

-print(player["rosterUnits"])
-print(guild["profile"]["name"])
+print(player["rosterUnit"])
+if guild["profile"] is not None:
+    print(guild["profile"]["name"])

-    cached = json.load(file)
+    cached: wire.PlayerProfile = json.load(file)
```

Each annotation turns the checking on for the code behind it, so the next run reports what
was hidden:

```text
report.py:7:24: error[invalid-typed-dict-key] Unknown key "rosterUnits" for TypedDict `PlayerProfile` - did you mean "rosterUnit"?
report.py:11:13: error[not-subscriptable] Cannot subscript object of type `None` with no `__getitem__` method
report.py:11:27: error[invalid-typed-dict-key] Unknown key "currentTeir" for TypedDict `Relic` (subscripted object has type `Relic | None`)
report.py:25:14: error[invalid-typed-dict-key] Unknown key "rosterUnits" for TypedDict `PlayerProfile` - did you mean "rosterUnit"?
```

Repeat until a run reports nothing. An annotation on a value read from a file is a claim,
not a check: the type checker takes your word that the file holds a player. To have the
value itself checked, read it with `msgspec.json.decode(data, type=wire.PlayerProfile)`,
which applies the rules in
[Checking a dictionary as it is decoded](#checking-a-dictionary-as-it-is-decoded). Those
rules require every declared key, so a file saved before Comlink added a key is refused.

To see whether the types reach a value, ask for its type:

```python
from typing import reveal_type

from swgoh_comlink import SwgohComlink

with SwgohComlink() as comlink:
    reveal_type(comlink.get_player(allycode=245866537))
    reveal_type(comlink.get_player(allycode=245866537, enums=True))
```

```text
report.py:6:17: info[revealed-type] Revealed type: `PlayerProfile`
report.py:7:17: info[revealed-type] Revealed type: `dict[str, Any]`
```

A value shown as `dict[str, Any]`, `Any` or `Unknown` is not checked.

### If your type checker now reports errors

This section explains each kind of report. A `TypedDict` is not a `dict[str, Any]` to a type
checker, so a function of yours that is annotated `dict` or `dict[str, Any]` no longer
accepts what these methods return. One
annotated `list[dict[str, Any]]` no longer accepts a list out of a response, such as
`game_data["units"]`. Nothing is wrong at runtime. Annotate the function with the `wire` type,
such as `list[wire.UnitDef]`. If it only reads the value, `collections.abc.Mapping[str, Any]`
and `Sequence[Mapping[str, Any]]` accept both the typed and the plain form.

The library's own functions accept the typed values as they are:

| You pass | To |
|----------|----|
| A player from `get_player()` | `StatCalc.calc_player_stats()`, `StatCalcAsync.acalc_player_stats()`, `get_omicron_breakdown()` |
| A unit of `player["rosterUnit"]` | `StatCalc.calc_char_stats()`, `calc_ship_stats()`, `calc_char_gp()`, `calc_ship_gp()` and the `acalc_` methods of `StatCalcAsync` |
| A guild from `get_guild()` | `get_guild_activity()` |
| A collection of `get_game_data()`, such as `game_data["units"]` or `game_data["skill"]` | Every helper that reads game data: `get_playable_units()`, `get_unit_abilities()`, `get_omicron_breakdown()`, `get_mod_catalog()` and the others |
| The metadata from `get_game_metadata()` | `get_game_config()`, `get_game_config_int()` |
| The events from `get_events()` | `get_event_schedule()` |

`get_playable_units()` and `get_current_datacron_sets()` return some of the records they are
given, so they return a list of the type they were given: `list[wire.UnitDef]` for
`game_data["units"]`.

The calculator adds `stats` and `gp` to each unit. Those keys are not part of Comlink's
response, so a type checker rejects `unit["stats"]` on the unit you passed in. Read them from
the value the calculator returns, which is a plain `dict[str, Any]`:

```python
from swgoh_comlink import StatCalc, SwgohComlink

calc = StatCalc()

with SwgohComlink() as comlink:
    player = comlink.get_player(allycode=245866537)

calculated = calc.calc_player_stats(player)
print(calculated["rosterUnit"][0]["gp"])
```

If you subclass `StatCalc` or `StatCalcAsync` and override one of the methods in the table, a
type checker reports the override until its parameters are widened to match. See the
[Migration Guide](migration.md#12-typed-responses).

## `decode_as` with a generated model

`swgoh_comlink.models` has one class for every object in a response. Pass one as `decode_as`
and the call returns an instance of it. The [Models API](api/models.md) lists every class and
its attributes.

```python
from swgoh_comlink import SwgohComlink, models

with SwgohComlink() as comlink:
    player = comlink.get_player(allycode=245866537, decode_as=models.PlayerProfile)

print(player.name, player.level)
for unit in player.roster_unit[:3]:
    relic = unit.relic.current_tier if unit.relic else None
    print(unit.definition_id, unit.current_rarity, relic)
```

Pass the class itself, not its name in quotes. The call's return type is the class you pass,
so a type checker knows `player.roster_unit[0].definition_id` is a `str`.

Every method in [the table](#which-methods-have-typed-responses) works this way. Pass the
class listed for the method, from `models`:

```python
from swgoh_comlink import SwgohComlink, models

with SwgohComlink() as comlink:
    events = comlink.get_events(decode_as=models.Events)
    arena = comlink.get_player_arena(allycode=245866537, decode_as=models.PlayerArenaProfile)
    metadata = comlink.get_game_metadata(decode_as=models.GameMetadata)

print(len(events.game_event), metadata.latest_gamedata_version)
for profile in arena.pvp_profile:
    print(profile.tab, profile.rank)
```

Each class has the same name as its `TypedDict` in `wire`. The attributes are the response
keys in snake_case: `rosterUnit` becomes `roster_unit`, `currentRarity` becomes
`current_rarity`. The value types follow the same rules as the typed dictionaries above.

Decoding is forgiving about what Comlink leaves out and adds:

| The response has | The model has |
|------------------|---------------|
| A key the class declares | Its value |
| `null` for an object | `None` |
| No such key | A default: `""`, `0`, `False`, `[]`, or `None` for an object |
| A key the class does not declare | Nothing: the key is dropped |

A value of the wrong type is an error; see [Errors](#errors). So is an object that has keys,
none of which the class declares: that is some other response, such as the one for a
different method, and it would otherwise decode to a model that holds nothing. An empty
object `{}` is not an error, and decodes to a model with every attribute at its default.

Each response class in the [Models API](api/models.md#responses) links to its attributes.

`get_guild()` returns the guild itself, as it does without `decode_as`, not the
`{"guild": ...}` object Comlink wraps it in. A response whose `guild` is `null` raises
`SwgohComlinkDecodeError`, where the call without `decode_as` returns `None`.

The async client works the same way:

```python
import asyncio

from swgoh_comlink import SwgohComlinkAsync, models


async def main() -> None:
    async with SwgohComlinkAsync() as comlink:
        player = await comlink.get_player(allycode=245866537, decode_as=models.PlayerProfile)
        # Comlink sends member names and galactic power only with the recent activity info.
        guild = await comlink.get_guild(
            player.guild_id, include_recent_guild_activity_info=True, decode_as=models.Guild
        )

    strongest = max(guild.member, key=lambda member: int(member.galactic_power))
    print(strongest.player_name, strongest.galactic_power)


asyncio.run(main())
```

## `decode_as` with your own type

A generated model builds every object in the response. When you read a few fields, declare a
type with just those. Everything else in the response is skipped without being built.

```python
import msgspec

from swgoh_comlink import SwgohComlink


class RosterEntry(msgspec.Struct, rename="camel"):
    definition_id: str
    current_level: int = 0


class Roster(msgspec.Struct, rename="camel"):
    name: str
    roster_unit: list[RosterEntry]


with SwgohComlink() as comlink:
    roster = comlink.get_player(allycode=245866537, decode_as=Roster)

print(roster.name, len(roster.roster_unit))
```

`rename="camel"` maps your snake_case attributes to Comlink's camelCase keys. A field
without a default is required: a response that lacks it is an error. Give a default to any
field Comlink might leave out.

`decode_as` accepts any type msgspec can decode into, including a dataclass or a `TypedDict`
whose field names are the response keys, and generic types such as `dict[str, str]` or
`list[MyUnit]`.

For `get_guild()`, declare the fields of the guild, as `models.Guild` does: `profile`,
`member` and so on. If your type declares a `guild` field instead, it describes the whole
`{"guild": ...}` object that Comlink sends, and that is what it is decoded from.

This matters most for game data, which is by far the largest response:

```python
import msgspec

from swgoh_comlink import SwgohComlink
from swgoh_comlink.helpers import DataItems


class UnitName(msgspec.Struct, rename="camel"):
    base_id: str = ""
    name_key: str = ""


class Units(msgspec.Struct):
    units: list[UnitName] = []


with SwgohComlink() as comlink:
    game_data = comlink.get_game_data(items=DataItems.UNITS, include_pve_units=False, decode_as=Units)

name_keys = {unit.base_id: unit.name_key for unit in game_data.units}
```

### How much faster

Time to decode one recorded response with msgspec 0.23, on one machine. Each figure is the
middle one of repeated runs: 30 for the player profile and 5 for the game data. They leave
out the network and vary with the machine, so read them as ratios:

| Python | Decoding into | Player profile, 3.7 MB | Full game data, 394 MB |
|--------|---------------|------------------------|------------------------|
| 3.14 | A dictionary (the default) | 15 ms | 1.9 s |
| 3.14 | The generated model | 5 ms | 0.65 s |
| 3.14 | A type declaring two fields | 2 ms | 0.2 s |
| 3.11 | A dictionary (the default) | 15 ms | 7.3 s |
| 3.11 | The generated model | 7 ms | 3.0 s |
| 3.11 | A type declaring two fields | 2 ms | 0.2 s |

The Python version matters only for a large response decoded into many objects. Python 3.11
runs its garbage collector many times while the objects of a full game data response are
built, which is most of the 7.3 s and the 3.0 s; with the collector turned off the same two
decodes took 1.3 s and 0.5 s. A type that declares a few fields builds few objects, so it
takes the same time on both versions.

`decode_as` changes how the response is decoded, not what Comlink sends. To make the
response itself smaller, see [Fetching Game Data](game-data.md).

## Methods without a generated model

Three methods take `decode_as` but have no class in `models`, so you name the shape:

```python
from swgoh_comlink import SwgohComlink

with SwgohComlink() as comlink:
    # With unzip=True the response maps each file name to its text.
    files = comlink.get_localization(locale="ENG_US", unzip=True, decode_as=dict[str, str])

    # Each enum maps its member names to their numbers.
    enums = comlink.get_enums(decode_as=dict[str, dict[str, int]])

print(sorted(files), len(enums))
```

`get_unit_stats()` is the third: its response comes from the stats service, so pass a type
of your own such as `list[MyUnit]`.

`get_name_spaces()`, `get_livez()`, `get_readyz()` and `get_latest_game_data_version()` do
not take `decode_as`.

## What `decode_as` changes about a call

The request is the same with and without `decode_as`. Three methods do less afterwards:

- **`get_game_data()`** raises `SwgohComlinkValueError` when `strip_empty=True` is also
  passed. `strip_empty` edits the dictionary, and a decoded response is not one.
- **`get_game_metadata()`** does not update the client's cached game and localization
  versions from a decoded response. The next call that needs a version fetches the metadata
  itself. See [the version cache](game-data.md#the-version-cache).
- **`get_enums()`** fetches the enums on every call. A decoded response is neither read from
  the enums cache nor stored in it.

The generated models describe the default `enums=False`. Decoding an `enums=True` response
into one fails on the first enum attribute, because it holds a name where the class expects
a number. With `enums=True`, use the dictionary or a type of your own that declares those
fields as `str`.

## Errors

| Problem | Raised | Request sent? |
|---------|--------|---------------|
| msgspec is not installed | `ImportError` | No |
| `decode_as` is not a type msgspec can decode into, such as a class name in quotes | `SwgohComlinkTypeError` | No |
| `decode_as` and `strip_empty=True` together | `SwgohComlinkValueError` | No |
| The response does not match the type | `SwgohComlinkDecodeError` | Yes, carried out |

An HTTP error status is raised as usual, before anything is decoded.

`SwgohComlinkDecodeError` names the type and where in the response the mismatch is. It does
not include the response body:

```python
from swgoh_comlink import SwgohComlink, SwgohComlinkDecodeError, models

with SwgohComlink() as comlink:
    try:
        comlink.get_player(allycode=245866537, enums=True, decode_as=models.PlayerProfile)
    except SwgohComlinkDecodeError as exc:
        print(exc)
```

```text
The service response could not be decoded as PlayerProfile: Expected `int`, got `str` - at `$.rosterUnit[0].currentRarity`
```

A generated model given some other response, here a guild class for a player, says so:

```text
The service response could not be decoded as Guild: the response is an object that has none of the keys Guild declares. Check that this is the class for the method called
```

msgspec's own exception is kept as `exc.__cause__`. The other exceptions are covered in
[Errors](errors.md).

## Inspecting a model

Printing a whole player or the game data fills the terminal: the text of one decoded player
profile runs to megabytes. Go to the part you want first, then:

```python
import msgspec

from swgoh_comlink import models

# The attribute names of an instance, or the full declaration of a class
player.__struct_fields__
msgspec.structs.fields(models.Unit)

# One object and everything under it, as plain dictionaries with Comlink's keys
unit = player.roster_unit[0]
msgspec.to_builtins(unit.relic)

# The same as indented JSON
print(msgspec.json.format(msgspec.json.encode(unit.relic), indent=2).decode())
```

`msgspec.structs.asdict(unit)` goes one level deep and keeps the snake_case attribute names.
With [rich](https://rich.readthedocs.io/) installed, `from rich import pretty; pretty.install()`
makes the REPL print models indented.

`msgspec.to_builtins(player)` turns a whole model into a dictionary with Comlink's keys.
It is not always the dictionary Comlink sent: it has every key the class declares, with
the default for each one the response left out, and none of the keys the class does not
declare. Keep the dictionary from a call without `decode_as` when you need the response
exactly as it arrived.

### Models, `StatCalc` and the helpers

`StatCalc` and the helper functions read dictionaries, and the calculator writes `stats` and
`gp` into the units it is given. A model cannot take either, so these functions refuse one.
Given a model or a list of models, they raise `SwgohComlinkTypeError` before doing any work:

```text
calc_player_stats(): 'players' is a msgspec model (PlayerProfile), and this function reads
dictionaries. Call the client method without decode_as, or convert the model first with
msgspec.to_builtins().
```

Do one of the two things it names:

```python
import msgspec

from swgoh_comlink import StatCalc, SwgohComlink, models

calc = StatCalc()

with SwgohComlink() as comlink:
    # The dictionary, which is already typed
    player = comlink.get_player(allycode=245866537)
    # Or the model, converted for the calculator
    model = comlink.get_player(allycode=245866537, decode_as=models.PlayerProfile)

calculated = calc.calc_player_stats(player)
calculated = calc.calc_player_stats(msgspec.to_builtins(model))
```

The check looks at each argument and, for a list or tuple, at its first item. A model
placed deeper, such as inside a dictionary you built yourself, is not recognised and fails
later with an `AttributeError`.

## Where the types come from

`wire` and `models` are generated by `.github/scripts/gen_types.py` from the OpenAPI
description that Comlink itself serves at `/openapi.json`, so the two always declare the same
classes and keys. The copy they were generated from is
[`docs/ref/openapi.json`](https://github.com/swgoh-utils/comlink-python/blob/main/docs/ref/openapi.json),
which gives its version as 0.41.1. The same run writes the [Models API](api/models.md) page.
A few consequences:

- **A key newer than the types is not in them.** If Comlink starts sending a key the classes
  do not declare, a model drops it and the typed dictionary does not list it. The dictionary
  itself still holds the key.
- **The types say every key is present.** Comlink's description marks nothing as required,
  so the typed dictionaries treat every key as always there. A response from an older
  Comlink can lack a newer key. Comlink 4.5.0, for example, does not send
  `appliedOverchargePoints` in a player's `eraUnitStatus`, `eadpAchievementCode` in the
  metadata's `eadpParameters`, or the `overchargeDefinition` collection of the game data.
  Reading such a key passes a type checker and raises `KeyError`. Run a Comlink that serves
  the same description, or read a key your Comlink may not send with `.get()`. A model
  copes, because missing keys take defaults. Passing a `wire` class as `decode_as` does
  not: it checks the response strictly and fails on a missing key. Prefer `models` for
  `decode_as`.
- **The classes were checked against a running Comlink.** For all ten methods, the response
  of the Comlink that description came from was compared with its class key by key: the classes declared every key
  Comlink sent, and Comlink sent every key they declare. The one gap is
  `get_segmented_content()`, which returned no segments, so the classes inside
  `SegmentedContentResponse` have not been seen with data. The integration tests repeat the
  check when the Comlink under test serves that description, and skip it otherwise.
  Decoding is strict, so if a class raises `SwgohComlinkDecodeError` on a normal
  response from another Comlink version, the message names the key at fault; please report
  it, and use the dictionary or a type of your own in the meantime.
- **Models are left out of garbage collection.** Most generated classes are created with
  msgspec's `gc=False`, which makes large responses cheaper to decode. A decoded response
  never contains a reference cycle, so this is safe as long as you do not build one by
  assigning a model into something it already contains.
