# Fetching Game Data

`get_game_data()` can return far more data than most programs need. This page shows what a
full fetch costs, and how to ask for less.

## What a full fetch costs

Measured against a public Comlink release, game data version 0.41.1, with
`get_game_data(include_pve_units=False)` and no `items`:

| Measure | Value |
|---------|-------|
| Decoded response | 348 MB |
| Time | about 37 to 42 seconds |
| JSON decoding | 1.6 to 1.9 seconds of that |
| Peak memory | about 1.3 to 1.8 GB above the program's baseline |

These numbers vary with the game data version, the machine and the network, and they grow
as the game does. `include_pve_units` defaults to `True`; the figures above use `False`. The 405 MB in the table of
[Limiting Response Size](api/comlink.md#limiting-response-size) is a full fetch with PvE units,
from an earlier measurement.

Comlink assembles the whole response before it sends it, so a smaller request is faster and
uses less memory on both sides. Compare the same call limited to one collection:

```python
from swgoh_comlink import SwgohComlink

with SwgohComlink() as comlink:
    game_data = comlink.get_game_data(items="units", include_pve_units=False, strip_empty=True)
```

Against the same release this returns only the `units` collection, 3,735 records.

## Ask for the collections you need

### `items`

`items` selects collections by name or by number. The clearest way is `DataItems`, an
`IntFlag` enum with one member per collection. Combine members with `|`:

```python
from swgoh_comlink import SwgohComlink
from swgoh_comlink.helpers import DataItems

with SwgohComlink() as comlink:
    units = comlink.get_game_data(items=DataItems.UNITS)
    gear = comlink.get_game_data(items=DataItems.EQUIPMENT | DataItems.RECIPE)
```

Use `|`, not `+`: some members are aliases of the same bit, and adding them sets a
different one. See [`DataItems`](api/helpers.md#dataitems).

You can also pass a string. These all work:

| Form | Example | Meaning |
|------|---------|---------|
| `DataItems` member name | `"UNITS"` | The `units` collection |
| Legacy name | `"UnitDefinitions"` | The same bit |
| Segment name | `"Segment1"` | The collections of `DataItems.SEGMENT1` |
| `"ALL"` | `"ALL"` | Every collection |
| A number | `"137438953472"` | That bitmask, passed through |

In 2.10 a name matches whatever its case: `items="units"` fetches `units`. Before 2.10 it
did not match, and the call fetched every collection. The exact spelling is tried first, so a
name that worked before gives the same result. `Constants.get_names()` lists the names that
resolve, and `Constants.get("units")` shows the value one resolves to.

A name that resolves to nothing still sends `-1`, which asks for every collection, but
now emits a `SwgohComlinkDeprecationWarning` that names the input and suggests close
matches. In v3 it raises. If you see the warning, check the spelling:

```python
from swgoh_comlink import SwgohComlink

with SwgohComlink() as comlink:
    comlink.get_game_data(items="unit")
# SwgohComlinkDeprecationWarning: items='unit' is not a recognised game data collection name,
# so ALL collections are being fetched (items=-1), which is a very large response.
# Did you mean: UNITS? Passing an unrecognised name will raise an error in v3.
```

A name that matches two different values after case is ignored counts as unrecognised.

The largest collections, by record count in the same release, show where the size is:

| Collection | `DataItems` member | Records |
|------------|--------------------|---------|
| `effect` | `EFFECT` | 65,131 |
| `challenge` | `CHALLENGE` | 24,224 |
| `statProgression` | `STAT_PROGRESSION` | 7,564 |
| `ability` | `ABILITY` | 6,922 |
| `units` | `UNITS` | 3,735 |

### `strip_empty`

`/data` always returns every collection key. Collections you did not ask for come back
empty (`[]`) or `None`. With `strip_empty=True` the client drops them, so the result has
only what you requested. Falsy scalars such as `0` and `""` are kept. Check values, not the
number of keys, when you test whether a collection was returned.

### `include_pve_units`

`include_pve_units` is passed to Comlink and defaults to `True`. With `False`, Comlink leaves
the units that exist only for PVE content out of `units`. `GameDataBuilder` passes `False`.

### `request_segment`

`request_segment` is the older way to ask for less: an integer from 0 to 4, where 0, the
default, means every collection. It is ignored when `items` is given. `DataItems.SEGMENT1` to `SEGMENT4` hold the collections that
`request_segment=1` to `4` return, so a segment can be requested with `items`, and the
request can be narrowed from there. Prefer `items`: a segment is far larger than the one or
two collections most programs read.

### What `GameDataBuilder` requests

[`GameDataBuilder`](api/statcalc.md#gamedatabuilder-gamedatabuilderasync) makes one
`get_game_data()` call with `include_pve_units=False` and ten collections:

```python
from swgoh_comlink.helpers import DataItems

items = (
    DataItems.CATEGORY
    | DataItems.SKILL
    | DataItems.EQUIPMENT
    | DataItems.XP_TABLE
    | DataItems.STAT_PROGRESSION
    | DataItems.STAT_MOD_SET
    | DataItems.RELIC_TIER_DEFINITION
    | DataItems.UNITS
    | DataItems.ERA_DEFINITION
    | DataItems.OVERCHARGE
)
```

That is all `StatCalc` needs. The last two serve `calc_era_stats` and Overcharge. A Comlink
release before 4.6.0 answers a request for `DataItems.OVERCHARGE` with HTTP 400; the
builder then repeats the call without the last two and logs a warning. On the async builder, turning the response into StatCalc
tables runs in a worker thread; the JSON decode of the response itself does not (see
[below](#json-decoding-and-the-event-loop)).

## Which collections each helper needs

Helpers that read game data take collections, not a client. Ask `get_game_data()` for the
members below, then pass the collections they name. Members that are aliases of one bit,
such as `STAT_MOD` and `STAT_MOD_SET`, return the same collections.

| Helper | Request | Collections read |
|--------|---------|------------------|
| `get_playable_units`, `get_unit_gear_tiers` | `UNITS` | `units` |
| `get_unit_abilities` | `UNITS | SKILL | ABILITY` | `units`, `skill`, `ability` |
| `get_omicron_breakdown` | `SKILL | UNITS | ABILITY` | `skill`, `units`, `ability` (optional) |
| `get_omicron_skills`, `get_tw_omicrons` | `SKILL` | `skill` |
| `get_ability_upgrade_costs` | `UNITS | SKILL | RECIPE` | `units`, `skill`, `recipe` |
| `get_gear_craft_tree` | `EQUIPMENT | RECIPE` | `equipment`, `recipe` |
| `get_relic_promotion_costs` | `TABLE | RECIPE` | `table`, `recipe` |
| `ItemNames`, `get_named_rewards` | `MATERIAL | EQUIPMENT | UNITS`, plus a member for each other item type you name | `material`, `equipment`, `units`, and for other item types `mysteryBox`, `mysteryStatMod` and `statModSet`, `playerTitle`, `playerPortrait`, `artifactDefinition`, `lightspeedToken` |
| `get_mod_catalog` | `STAT_MOD` | `statMod`, `statModSet` |
| `get_conquest_feats` | `CHALLENGE | CONQUEST` | `conquestDefinition`, `challenge`, `artifactDefinition` (optional) |
| `get_data_disc_names` | `CONQUEST` | `artifactDefinition` |
| `get_player_title_names` | `PLAYER_TITLE` | `playerTitle` |
| `get_era_units` | `ERA_DEFINITION` | `eraDefinition` |
| `get_raid_leaderboard_ids` | `CAMPAIGN` | `campaign` |
| `get_tb_star_thresholds`, `get_tb_platoon_definitions` | `TERRITORY_BATTLE_DEFINITION` | `territoryBattleDefinition` |
| `get_tb_mission_requirements` | `TERRITORY_BATTLE_DEFINITION | CAMPAIGN | CATEGORY` | `territoryBattleDefinition`, `campaign`, `category` |
| `get_tb_mission_scores` | `TERRITORY_BATTLE_DEFINITION | TABLE` | `territoryBattleDefinition`, `table` |
| `get_current_datacron_sets` | `DATACRON` | `datacronSet` |
| `get_datacron_dismantle_value`, `get_datacron_dismantle_total` | `DATACRON | RECIPE` | `datacronSet`, `recipe` |

`DataItems.TABLE` is an alias of `XP_TABLE`: it returns `xpTable` as well as `table`.
`get_event_schedule` reads `get_events()`, `get_game_config` reads `get_game_metadata()`,
and the guild and arena helpers read their own endpoints, so none of them needs
`get_game_data()`. Each helper's entry in the [Helpers API](api/helpers.md) has the details.

## The version cache

`/data` and `/localization` need the current version string. When you call
`get_game_data()` or `get_localization()` without one, the client asks `/metadata` once and
keeps the answer for `version_cache_ttl` seconds (an hour by default), instead of asking
before every call. Passing `version=` or `localization_id=` skips the lookup.

`get_latest_game_data_version()` returns the cached versions as
`{"game": ..., "language": ...}`. Use it to learn whether the game data changed before you
download it again. `refresh=True` bypasses the cache, and `invalidate_version_cache()`
discards it:

```python
from swgoh_comlink import SwgohComlink
from swgoh_comlink.helpers import DataItems

with SwgohComlink() as comlink:
    known = "0.41.1:ABC"  # the version you stored with your last download
    latest = comlink.get_latest_game_data_version(refresh=True)["game"]
    if latest != known:
        game_data = comlink.get_game_data(version=latest, items=DataItems.UNITS, strip_empty=True)
```

A successful `get_game_metadata()` call also refreshes the cache. Set the lifetime with
`version_cache_ttl` ([Configuration](configuration.md#caching)): `0` turns the cache off.

## Localization

A full localization response is large: in November 2026 `get_localization()` was 46 MB, and
`get_localization(unzip=True)` 228 MB (see the table in
[Limiting Response Size](api/comlink.md#limiting-response-size)). Ask for one language with
`locale`:

```python
from swgoh_comlink import SwgohComlink

with SwgohComlink() as comlink:
    english = comlink.get_localization(locale="ENG_US", unzip=True)
```

Against the same release as above, this was 13.4 MB and took about 2 seconds.

To read the strings, use `get_localization_dictionary()`. It fetches one language, which
arrives as a zipped bundle, and parses it into a `{key: text}` dictionary. Because it
unpacks data from a server, it enforces `LocalizationLimits`, with these defaults:

| Limit | Default |
|-------|---------|
| `max_archive_bytes` | 32 MiB |
| `max_expanded_bytes` | 64 MiB |
| `max_line_bytes` | 1 MiB |
| `max_records` | 500,000 |
| `max_entries` | 1,024 |

Exceeding one raises `SwgohComlinkValueError`. Pass `limits=LocalizationLimits(...)` to
raise one for a trusted source. These limits apply after the response has been received,
so they do not limit how much memory the download itself uses. For that, use
`max_response_bytes`.

## Response size limits

By default the client reads a response in full, however large. `max_game_data_bytes` caps
`/data` and `max_response_bytes` caps everything else, so that a request that returns far
more than you expected raises `SwgohComlinkValueError` instead of filling memory. They
count decoded bytes. [Limiting Response Size](api/comlink.md#limiting-response-size)
explains how the check works and lists measured sizes.

A cap that suits a narrow request will stop a full one. Measure the response to the call
you make once, and set the limit a little above it:

```python
from swgoh_comlink import SwgohComlink

MiB = 1024 * 1024
comlink = SwgohComlink(max_game_data_bytes=64 * MiB)
```

## JSON decoding and the event loop

The client decodes each response with Python's `json` module, in the thread that made the
call. On the sync client that is the calling thread. On `SwgohComlinkAsync` it is the event
loop's thread, so for a full game data fetch the decode alone stops the loop for about 2
seconds (the same release as above). Every other task waits, including timers and
network I/O, so a bot can miss a heartbeat.

You can avoid or shorten it in four ways:

- Request less, as above. Decoding takes longer the larger the response is.
- Pass `decode_as` with a type that declares only the fields you read. The decode still runs on
  the loop's thread, but it builds far less and finishes sooner. See
  [Typed Responses](typed-responses.md#decode_as-with-your-own-type).
- Run the fetch in a worker thread. One `SwgohComlink` can be shared between threads:

    ```python
    import asyncio

    from swgoh_comlink import SwgohComlink
    from swgoh_comlink.helpers import DataItems

    async def load_units(comlink: SwgohComlink) -> dict:
        return await asyncio.to_thread(
            comlink.get_game_data, items=DataItems.UNITS, include_pve_units=False, strip_empty=True
        )
    ```

- Fetch in a separate process, and hand your program the result.

The memory a full fetch needs, about 1.3 to 1.8 GB above baseline, is a reason to avoid it
in a small container whatever the decode costs.
