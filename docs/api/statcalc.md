# StatCalc / StatCalcAsync API

`StatCalc` and `StatCalcAsync` perform local stat and Galactic Power (GP)
calculations for game units without requiring an external `swgoh-stats` service.

## Quick Start

```python
from swgoh_comlink import SwgohComlink, StatCalc

comlink = SwgohComlink()
calc = StatCalc()  # fetches game data from GitHub on init

player = comlink.get_player(allycode=245866537)
calc.calc_roster_stats(player["rosterUnit"])

# Each unit in rosterUnit now has "stats" and "gp" keys
for unit in player["rosterUnit"]:
    print(unit.get("stats"), unit.get("gp"))
```

## Initialization

```python
# Default — fetches latest game data from GitHub
calc = StatCalc()

# Offline — supply pre-loaded game data
calc = StatCalc(game_data=my_game_data_dict)

# Fetch from a mirror or fork, and check the bytes against a known digest
calc = StatCalc(game_data_url="https://mirror.example/gameData.json", expected_sha256="<64 hex digits>")

# Async — same options on the factory
calc = await StatCalcAsync.create(expected_sha256="<64 hex digits>")
```

The `game_data` parameter accepts what `GameDataBuilder.build()` returns, or the `data` object
of `gameData.json` from the [swgoh-utils/gamedata](https://github.com/swgoh-utils/gamedata)
repository. Pass `payload["data"]`, not the whole file, which also has a `version` key.

### The default download

When `game_data` is omitted, the calculator downloads the latest `gameData.json`
from the `main` branch of that repository over `httpx2` (sync and async alike). HTTPS certificates are checked
against the operating system's trust store; see
[TLS: the OS trust store replaces certifi](../migration.md#tls-the-os-trust-store-replaces-certifi) for images
without CA certificates.
The download is capped at 64 MiB, counted after any gzip decoding; a larger body
raises `SwgohComlinkValueError`. The keyword-only options apply only to that download:

- `game_data_url` fetches from another URL instead of the default.
- `expected_sha256` hashes the downloaded bytes before parsing and raises
  `SwgohComlinkValueError` if they do not match.

Passing either option together with `game_data` raises `SwgohComlinkValueError`.

`gameData.json` has no Era or Overcharge tables. The default download therefore also fetches
four small files from the same repository, `eraDefinition.json`, `overchargeDefinition.json`,
`overchargeStatGroup.json` and `table.json`, and builds the tables as `GameDataBuilder` does.

- If one of them cannot be fetched or read, the calculator logs a `WARNING` and works without
  Overcharge. Only a failure to fetch `gameData.json` raises.
- With `game_data_url` set to another URL, or with `expected_sha256`, only the one file is
  fetched: another host may not serve the others, and the digest does not cover them. To use
  Overcharge then, host a file that includes the `eraData` and `overchargeData` tables, such as
  the saved result of `GameDataBuilder(comlink).build()`.

## Usage Examples

### Calculate stats for a single character

```python
unit = {
    "defId": "BOSSK",
    "rarity": 7,
    "level": 85,
    "gear": 13,
    "equipped": [],
    "skills": [],
}
calc.calc_char_stats(unit)
print(unit["stats"])  # "final" and "mods" stats (see Result shape)
print(unit["gp"])     # galactic power
```

### Calculate stats for a ship

A ship's stats depend on its crew. Pass the ship and its crew members, taken from the
player's roster as they come:

```python
from swgoh_comlink.helpers import base_id

player = comlink.get_player(allycode=245866537)
roster = {base_id(unit["definitionId"]): unit for unit in player["rosterUnit"]}

ship = roster["CAPITALFINALIZER"]
crew = [roster["GENERALHUX"]]
calculated = calc.calc_ship_stats(ship, crew)
print(calculated["gp"], calculated["stats"]["final"])
```

`calculated` is the same object as `ship`, with `stats` and `gp` added. Read them from the
returned value: a type checker knows the unit from `get_player()` by the keys Comlink sends,
and those two are not among them.

The ship must be given exactly the crew members the game data lists for it, or
`calc_ship_stats` raises `ValueError`. Since v2.10 the crew does not need to go through
`calc_char_stats` first: a crew member without a `gp` value has it computed on a copy, so
your crew dicts are not changed. `calc_roster_stats` finds each ship's crew in the roster
for you.

### Calculate stats for a full roster

```python
player = comlink.get_player(allycode=245866537)
calc.calc_roster_stats(player["rosterUnit"])
```

Characters are processed first, then ships (which depend on their crew stats). A ship whose crew
is not fully present in the roster is skipped (no `stats` or `gp` key) with a logged warning,
and processing continues with the remaining ships.

A bare roster does not say which units are the player's Era units, so every unit keeps its
`gp`, Era units included. To add up a player's Galactic Power, pass the player to
`calc_player_stats` instead (see [Era units and Galactic Power](#era-units-and-galactic-power)).

### Calculate stats for one or more players

```python
# Single player dict
player = comlink.get_player(allycode=245866537)
calc.calc_player_stats(player)

# List of player dicts
players = [
    comlink.get_player(allycode=245866537),
    comlink.get_player(allycode=123456789),
]
calc.calc_player_stats(players)
```

The player's Era units get `stats` but no `gp`, so the roster's `gp` adds up to the
player's Galactic Power (see [Era units and Galactic Power](#era-units-and-galactic-power)):

```python
galactic_power = sum(unit.get("gp", 0) for unit in player["rosterUnit"])
```

### Calculate GP only

```python
gp = calc.calc_char_gp(unit)
ship_gp = calc.calc_ship_gp(ship_unit, crew_list)
```

### Apply a datacron

A player owns many datacrons and picks one per squad when they deploy, so there
is no such thing as "this unit's stats with datacrons", only "this unit's stats
with *this* datacron". Name the one you mean:

```python
player = comlink.get_player(allycode=245866537)
datacron_id = player["datacron"][0]["id"]
calculated = calc.calc_player_stats(player, datacron_id=datacron_id)

unit = calculated["rosterUnit"][0]
print(unit["stats"]["final"])     # unchanged by the datacron
print(unit["stats"]["datacron"])  # what the datacron adds to this unit
```

`calc_player_stats` takes a datacron **id** and looks it up in the player's own
`datacron` collection, raising `KeyError` if the player does not own it.
`calc_roster_stats` and `calc_char_stats` take the datacron **object**, having
no player to look it up in:

```python
datacron = next(d for d in player["datacron"] if d["id"] == datacron_id)
calc.calc_char_stats(unit, datacron)
```

Leave the argument out and nothing changes: no `datacron` key appears and the
output is the same as before.

#### Combining the buckets

The `datacron` bucket is deliberately **not** summed into `final`. Add the two
to get a unit's stats as it would fight with that datacron:

```python
stats = unit["stats"]
combined = {
    name: stats["final"].get(name, 0) + stats["datacron"].get(name, 0)
    for name in stats["final"] | stats["datacron"]
}
```

That addition is correct for **every** stat, including ones reported as
percentages such as Armor and Resistance. Those are converted non-linearly, so
a raw percentage could not simply be added to them; the bucket instead holds
the amount the datacron actually adds on top of everything else.

Worth knowing:

- **Ships never get a bucket.** Datacrons are a squad mechanic and no game mode
  applies one to a fleet battle, so ship stats are unaffected.
- **Affixes are gated per unit.** Each affix requires a gear tier and a relic
  tier, so the same datacron adds different amounts to different units. Relic
  tiers in the game data count the locked and unlocked states as their first
  two values, so a `requiredRelicTier` of 5 means relic 3 as a player counts it.
- **Percentages apply as the datacron card shows them.** A stat's affix
  percentages are summed, rounded to two decimals, and then applied to the
  unit's base plus gear stats. Mods do not count toward that total.

### Era units and Overcharge

Overcharge raises an Era unit's stats in Era Arena and the Coliseum. `calc_player_stats`
reads it from the player and adds an `overcharge` bucket to each of the player's own Era
units:

```python
from swgoh_comlink import StatCalc, SwgohComlink

comlink = SwgohComlink()
calc = StatCalc()
player = comlink.get_player(allycode=314927874)

for unit in calc.calc_player_stats(player)["rosterUnit"]:
    if "overcharge" in unit.get("stats", {}):
        print(unit["definitionId"], unit["stats"]["final"], unit["stats"]["overcharge"])
```

!!! important "Game data for Overcharge"
    Overcharge and `calc_era_stats` need the Era and Overcharge tables. Two sources have them:

    - **The default download.** `StatCalc()` and `await StatCalcAsync.create()` build them from
      files published beside `gameData.json` (see [the download](#the-default-download)).
    - **`GameDataBuilder`**, from Comlink 4.6.0 or later.

    `gameData.json` alone does not have them, so neither does a calculator given only that file
    through `game_data`, `game_data_url` or `expected_sha256`. Without the tables,
    `calc_player_stats` leaves the bucket out and logs one warning, and `calc_era_stats` raises
    `SwgohComlinkValueError`.

If you have only the roster, pass the statuses along:

```python
calc.calc_roster_stats(player["rosterUnit"], overcharge=player["eraUnitStatus"])
```

Do not pass `loanedEraUnitStatus` there: it belongs to the loaned units, which are not in the
roster.

#### Loaned units are not roster copies

During an Era the game lends every player some existing characters for the Era's modes. A
loaned unit shares only its name with the copy a player may have in the roster. The game
builds it at the player's loaned-unit Era level, whatever the state of the player's own copy
and whether or not the player owns one.

| | Own Era unit | Loaned unit | Roster copy of a loaned character |
|-|--------------|-------------|-----------------------------------|
| In the player data | `rosterUnit` and `eraUnitStatus` | `loanedEraUnitStatus` only | `rosterUnit`, if the player owns the character |
| Level, gear and relic | The unit's own Era level, already in its roster entry | The one Era level all loaned units share (`loanedUnitEraLevel`), at 7 stars | What the player has built |
| Mods | None | None | The player's |
| Overcharge | From `eraUnitStatus` | From `loanedEraUnitStatus` | None |
| Galactic Power | None until the Era ends | None | Counts |
| Calculated by | `calc_player_stats` and `calc_era_stats` | `calc_era_stats` | `calc_player_stats` |

The two can be far apart. For one player, both units being called `VADER`:

| | Speed | Health |
|-|-------|--------|
| Roster copy, mods included | 255 | 61,010 |
| Loaned unit | 121 | 22,974 |
| Loaned unit with Overcharge | 223 | 43,191 |

!!! warning "Do not combine the two"
    Never add a loaned unit's `overcharge` to the roster copy's `final`, or pass a
    `loanedEraUnitStatus` entry to `calc_char_stats` with a roster unit. Either gives stats
    that no unit in the game has. `calc_era_stats` pairs each loaned unit with its own
    Overcharge.

#### Every unit in Era Arena and the Coliseum

Those modes field the player's own Era units and the loaned units, and apply no mods or
datacrons. `calc_era_stats` calculates all of them, and `loaned` tells them apart:

```python
for unit in calc.calc_era_stats(player):
    stats = unit["stats"]
    in_battle = {
        name: stats["final"].get(name, 0) + stats["overcharge"].get(name, 0)
        for name in stats["final"] | stats["overcharge"]
    }
    print(unit["defId"], unit["loaned"], unit["eraLevel"], in_battle["Speed"])
```

To get only the loaned units, filter on `loaned`:

```python
loaned = {unit["defId"]: unit["stats"] for unit in calc.calc_era_stats(player) if unit["loaned"]}
```

Each result is a new, normalized unit; the player is not modified, and no loaned unit is added
to `rosterUnit`. The units are identified by `defId` (`"VADER"`), where roster units have a
`definitionId` (`"VADER:SEVEN_STAR"`).

- **The player's own Era units** come from `rosterUnit`, whose level, gear and relic the
  game keeps at the unit's Era level. Their mods are left out.
- **Loaned units** are built from the Era level the player's loaned units share,
  `loanedUnitEraLevel`: that level's unit level, gear tier, the first gear slots of that
  tier and relic tier, at 7 stars.
- **No unit carries `gp`**: neither kind adds to the player's Galactic Power.
- **`stats["overcharge"]`** holds what Overcharge adds, kept beside `final` as the
  `datacron` bucket is, so `final + overcharge` is the unit as it fights. A stat group's
  levels fill its tiers in order (in Era 11, 4 levels, then 8, then 12), each level adding
  its tier's stats. Percentages such as Health and Offense apply to the unit's base stats, as
  mod percentages do: gear counts only through the Strength, Agility and Tactics it adds.
  Each is rounded down to whole points.
- Abilities are left out: they do not change stats.

To add the Overcharge of one of the player's own Era units yourself, pass its entry from
`eraUnitStatus` to `calc_char_stats`:

```python
unit = next(u for u in player["rosterUnit"] if u["definitionId"].startswith("MOROFF:"))
status = next(s for s in player["eraUnitStatus"] if s["unitBaseId"] == "MOROFF")
calc.calc_char_stats(unit, overcharge=status)
```

When a unit gets both a `datacron` and an `overcharge` bucket, each holds what it adds to
`final` on its own. No game mode applies both, so add one or the other, never the two
together.

Overcharge stops applying in the game when the Era ends. The calculator does not check the
date: it calculates whatever Overcharge the player data holds.

#### Era units and Galactic Power

A player's Era units, those listed in the player's `eraUnitStatus`, add nothing to the
player's Galactic Power until their Era ends. Then they move to the player's legacy
collection and count in full, mods included. So:

- `calc_player_stats` calculates the stats of every unit but leaves `gp` out (both
  `unit["gp"]` and `unit["stats"]["gp"]`) for the units in `eraUnitStatus`. The other
  units' `gp` adds up to the player's Galactic Power. A ship crewed by an Era unit keeps
  its `gp`.
- `calc_era_stats` returns no `gp` for any unit.
- `calc_roster_stats` and `calc_char_stats` have no player to read `eraUnitStatus` from, so
  every unit they calculate carries `gp`.

Leaving `gp` out needs no Era tables, so it works with `gameData.json` alone.

## Result shape

The calculation methods write their results into the unit you pass in and return it.

For a character, after `calc_char_stats(unit)`:

| Key | Holds |
|-----|-------|
| `unit["gp"]` | Galactic Power, an `int`. |
| `unit["stats"]["final"]` | The unit's stats: base, gear and mods together. |
| `unit["stats"]["mods"]` | What the equipped mods add. It is already part of `final`. |
| `unit["stats"]["datacron"]` | Only when you passed a datacron: what it adds. It is not part of `final`. |
| `unit["stats"]["overcharge"]` | Only for a unit with an Overcharge status: what it adds, or empty when no levels are set. It is not part of `final`. |
| `unit["stats"]["gp"]` | The same value as `unit["gp"]`. |

Each of `final`, `mods`, `datacron` and `overcharge` maps a stat name to a number, such as `"Health"`,
`"Speed"` or `"Physical Damage"`. The names come from `StatCalc.STATS_NAME_MAP`. Stats the
game shows as percentages are fractions: an `"Armor"` of `0.5875` is 58.75%.

`calc_era_stats(player)` returns a new list instead. Each unit in it has a `stats` of the same
shape, always with an `overcharge` bucket and never with `gp`, and these keys:

| Key | Holds |
|-----|-------|
| `unit["defId"]` | The unit id, without the rarity: `"VADER"`. |
| `unit["loaned"]` | `True` for a loaned unit, `False` for the player's own Era unit. |
| `unit["eraLevel"]` | The unit's Era level. Loaned units all have the same one. |
| `unit["level"]`, `unit["gear"]`, `unit["rarity"]`, `unit["relic"]`, `unit["equipped"]` | The build the stats were calculated for. |

For a ship, after `calc_ship_stats(ship, crew)`:

| Key | Holds |
|-----|-------|
| `ship["gp"]` | Galactic Power, an `int`. |
| `ship["stats"]["final"]` | The ship's stats: base plus crew. |
| `ship["stats"]["crew"]` | What the crew adds. It is already part of `final`. |
| `ship["stats"]["gp"]` | The same value as `ship["gp"]`. |

A ship's stats are keyed by stat id as a string, not by name: `"1"` is Health, `"5"` is Speed
and `"6"` is Physical Damage. Look the names up in `StatCalc.STATS_NAME_MAP`.

`calc_roster_stats` and `calc_player_stats` fill in every unit of the roster this way, in
the list you passed, except that `calc_player_stats` leaves `gp` out for the player's Era
units (see [Era units and Galactic Power](#era-units-and-galactic-power)).

## Input formats

A unit can be given in either of two forms, and a method reads whichever it finds. A
unit with a `defId` is read as the normalized form; one without is read as the raw form.

| | Raw (from `get_player()`) | Normalized |
|-|---------------------------|------------|
| Unit id | `definitionId`, such as `"BOSSK:SEVEN_STAR"`; only the part before the colon is used | `defId`, such as `"BOSSK"` |
| Rarity, level, gear tier | `currentRarity`, `currentLevel`, `currentTier` | `rarity`, `level`, `gear` |
| Gear | `equipment` | `equipped` |
| Mods | `equippedStatMod` | `mods` or `equippedStatMod` |
| Abilities | `skill` | `skills` |
| Also read | `relic`, `purchasedAbilityId` | `relic`, `purchasedAbilityId` |

Ships and crew follow the same rule. `calc_roster_stats` also accepts a legacy form: a
`dict` keyed by unit id, whose values are lists of units in the older field names
(`currentRarity`, `currentLevel`, `currentTier`, `gear`, `equippedStatMod`, `skill`).
`equippedStatMod` and `skill` are read as `get_player()` returns them. It calculates
characters only, and reads no `relic`.

## Errors

The calculator raises built-in exceptions, not `SwgohComlinkException`s, except where
noted.

| Method | Raises |
|--------|--------|
| `StatCalc(...)`, `StatCalcAsync.create(...)` | `SwgohComlinkValueError` for a bad `expected_sha256`, a fetch option combined with `game_data`, a download over 64 MiB or a digest mismatch. `RuntimeError` when the download fails or is not game data. |
| `StatCalcAsync(...)` | `SwgohComlinkValueError` when `game_data` is missing (use `await StatCalcAsync.create()`) or `max_workers` is below 1. `SwgohComlinkTypeError` when `max_workers` is not an `int`. |
| `set_game_data`, `aset_game_data` | `SwgohComlinkValueError` naming a required table that is missing or `None`. The previous game data is kept. |
| `calc_char_stats`, `calc_ship_stats` | `KeyError` when the unit is not in the game data, or a raw unit lacks a field it needs. |
| `calc_ship_stats`, `calc_ship_gp` | `ValueError` when the crew has the wrong number of members, or a member is not in the ship's crew. |
| `calc_roster_stats` | Skips, rather than raising, a unit that is not in the game data (one `WARNING` per call lists how many) and a ship whose crew is not all in the roster (a `WARNING` per ship). |
| Every `calc_` and `acalc_` method | `SwgohComlinkTypeError` when a unit, a crew, a roster or a player is a `decode_as` model or a list of them. The message names the argument. See [Models, `StatCalc` and the helpers](../typed-responses.md#models-statcalc-and-the-helpers). |
| `calc_char_stats`, `calc_roster_stats` | `SwgohComlinkValueError` when `overcharge` is given and the game data has no Overcharge tables. `calc_player_stats` logs one warning instead, as it does in a subclass whose `calc_roster_stats` or `calc_char_stats` does not accept `overcharge`. |
| `calc_era_stats` | `SwgohComlinkValueError` when the game data has no Era or Overcharge tables, the player has no current Era and none is given, `era_id` is not the player's current Era, or the game data does not know the Era. Skips loaned units, with a `WARNING`, when the game data has no row for the player's loaned-unit Era level. |
| `calc_player_stats` | `TypeError` for anything else that is not a `dict` or `list`. `RuntimeError` for a `dict` without `rosterUnit`. `KeyError` when `datacron_id` is given and the player has no such datacron. |
| Any calculation | `RuntimeError` when no game data has been loaded. |

The `acalc_*` methods raise what the `calc_*` method they run raises.

## Async Usage (`StatCalcAsync`)

Use the async `create()` factory to fetch game data without blocking the event
loop, and the `acalc_*` methods to calculate stats. Each one runs the matching
`calc_*` method on the calculator's own worker threads, so a large roster or
guild does not stall the loop (for example a Discord bot's gateway heartbeat).

| Async method | Runs |
|--------------|------|
| `await calc.acalc_char_stats(unit, datacron=None, *, overcharge=None)` | `calc_char_stats` |
| `await calc.acalc_ship_stats(ship, crew)` | `calc_ship_stats` |
| `await calc.acalc_roster_stats(units, datacron=None, *, overcharge=None)` | `calc_roster_stats` |
| `await calc.acalc_player_stats(players, datacron_id=None)` | `calc_player_stats` |
| `await calc.acalc_era_stats(player, era_id=None)` | `calc_era_stats` |
| `await calc.aset_game_data(game_data)` | `set_game_data`, building the tables off the loop |

```python
from swgoh_comlink import SwgohComlinkAsync, StatCalcAsync

async with SwgohComlinkAsync() as comlink:
    calc = await StatCalcAsync.create()  # async fetch from GitHub

    player = await comlink.get_player(allycode=245866537)
    await calc.acalc_player_stats(player)
```

The inherited synchronous `calc_*` methods still work, but they block the event
loop while they run. `StatCalcAsync()` with no game data raises
`SwgohComlinkValueError`: it never fetches from `__init__`, because that would block
the loop. Use `await StatCalcAsync.create()`.

### Worker threads

- The `acalc_*` calls do not use the event loop's default executor. The calculator starts
  its own worker threads, named `swgoh-statcalc_<n>`, on the first call.
- **Concurrent calls are queued.** `max_workers` is a keyword-only argument of
  `StatCalcAsync(...)` and `create()`. The default is one worker when the interpreter has
  the GIL, so calls on one calculator run one at a time, and `asyncio.gather` over them is
  no faster than awaiting them in turn. More threads would take no less time in total and
  would keep the event loop waiting for the GIL for longer: in one measurement on one machine,
  the worst event-loop stall for 20 gathered players was about 350 ms with the default
  executor and about 22 ms with one worker, for the same total time. Your figures will vary. On a free-threaded build the threads run in
  parallel, and the default is one per CPU, at most 8.
- `acalc_player_stats` with a list sends one player at a time, so other queued calls can run
  between its players and cancelling the awaiting task stops it before the next player.
- Cancelling the awaiting task does not stop a calculation that has already started: it
  finishes, and still updates its input. A call that is still waiting in the queue is
  dropped.
- `aclose()`, or `async with`, stops the worker threads once the calls already queued have
  finished. Both are optional: the threads also stop when the calculator is garbage
  collected, and idle threads never keep the interpreter from exiting (a calculation that is running
  finishes first, so it delays exit until it is done). A call after `aclose()`
  starts new threads.
- `aset_game_data(game_data)` builds the tables in a worker thread, so a large payload does
  not stall the loop. It runs on the same threads, after the calls already queued.
  `create()` and `GameDataBuilderAsync.build()` also do their CPU work off the loop.
- Copying or pickling a calculator, and a child process forked from a program that used
  one, start their own worker threads on first use.

```python
from swgoh_comlink import StatCalcAsync, SwgohComlinkAsync

async with SwgohComlinkAsync() as comlink:
    async with await StatCalcAsync.create(max_workers=2) as calc:
        player = await comlink.get_player(allycode=245866537)
        await calc.acalc_player_stats(player)
```

The game data tables are only read during calculation, so concurrent `acalc_*`
calls on one instance are safe. `set_game_data()` and `aset_game_data()` may be
called while calculations are running: a calculation that has already started
finishes with the game data it started with, and later calculations use the new
game data. Do not touch a unit or player while its `acalc_*` call is in progress:
the worker thread updates it in place.

The same holds for the synchronous `StatCalc` shared between threads,
including on a free-threaded Python build.

With pre-loaded data (no async fetch):

```python
calc = StatCalcAsync(game_data=my_game_data_dict)
```

## Sharing Between Threads

One calculator can be shared between threads, and its `calc_*` methods can run
in parallel. They write results into the dicts you pass in, so two threads must
not calculate the same unit or player at the same time. See
[Threads and Event Loops](../thread-safety.md).

## GameDataBuilder / GameDataBuilderAsync

Instead of downloading the published game data from GitHub, you can build it
dynamically from a running Comlink service.

### Sync

```python
from swgoh_comlink import SwgohComlink, StatCalc, GameDataBuilder

comlink = SwgohComlink()
game_data = GameDataBuilder(comlink).build()
calc = StatCalc(game_data=game_data)
```

### Async

```python
from swgoh_comlink import SwgohComlinkAsync, StatCalcAsync, GameDataBuilderAsync

async with SwgohComlinkAsync() as comlink:
    game_data = await GameDataBuilderAsync(comlink).build()
    calc = StatCalcAsync(game_data=game_data)
```

The builder fetches only the collections required for stat calculation
(`units`, `skills`, `equipment`, `tables`, `statProgression`, `statModSets`,
`relicTierDefinitions`, `categories`), plus Eras and Overcharge, in a single
`get_game_data()` call and transforms them into the dict format expected by `StatCalc.set_game_data()`. A Comlink
release before 4.6.0 rejects the request for Overcharge; the builder then fetches the
rest again without Eras and Overcharge and logs a warning. The
async builder transforms the response in a worker thread. See
[Fetching Game Data](../game-data.md#what-gamedatabuilder-requests) for the `DataItems`
it asks for.

## API Reference

### StatCalc

::: swgoh_comlink.StatCalc.calculator.StatCalc
    options:
      show_root_heading: false
      show_root_toc_entry: false
      heading_level: 4
      show_if_no_docstring: false
      members:
        - __init__
        - set_game_data
        - calc_char_stats
        - calc_ship_stats
        - calc_roster_stats
        - calc_player_stats
        - calc_era_stats
        - calc_char_gp
        - calc_ship_gp

### StatCalcAsync

::: swgoh_comlink.StatCalc.calculator_async.StatCalcAsync
    options:
      show_root_heading: false
      show_root_toc_entry: false
      heading_level: 4
      show_if_no_docstring: false
      members:
        - __init__
        - create
        - acalc_char_stats
        - acalc_ship_stats
        - acalc_roster_stats
        - acalc_player_stats
        - acalc_era_stats

### GameDataBuilder

::: swgoh_comlink.StatCalc.data_builder.builder.GameDataBuilder
    options:
      show_root_heading: false
      show_root_toc_entry: false
      heading_level: 4
      show_if_no_docstring: false
      members:
        - __init__
        - build

### GameDataBuilderAsync

::: swgoh_comlink.StatCalc.data_builder.builder_async.GameDataBuilderAsync
    options:
      show_root_heading: false
      show_root_toc_entry: false
      heading_level: 4
      show_if_no_docstring: false
      members:
        - __init__
        - build
