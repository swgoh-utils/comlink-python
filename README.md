# comlink-python

[![CI](https://github.com/swgoh-utils/comlink-python/actions/workflows/ci.yml/badge.svg)](https://github.com/swgoh-utils/comlink-python/actions/workflows/ci.yml)
[![PyPI version](https://badge.fury.io/py/swgoh-comlink.svg)](https://pypi.org/project/swgoh-comlink/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Docs](https://img.shields.io/badge/docs-mkdocs-blue.svg)](https://swgoh-utils.github.io/comlink-python/)
[![Coverage](https://img.shields.io/badge/coverage-100%25-brightgreen.svg)](https://github.com/swgoh-utils/comlink-python)

## Description

A python wrapper for the [swgoh-comlink](https://github.com/swgoh-utils/swgoh-comlink) tool, plus an in-package local stat calculator (`StatCalc`).

Supports both **synchronous** and **asynchronous** usage via `SwgohComlink` and `SwgohComlinkAsync`.

**Requires Python 3.11 or higher.** Free-threaded CPython builds are supported as beta: the test suite runs on
3.14t, and [Threads and Event Loops](https://swgoh-utils.github.io/comlink-python/thread-safety/) lists what you
can share between threads.

## Installation

Install from [PyPI](https://pypi.org/project/swgoh-comlink/):

```bash
# Add to a uv-managed project
uv add swgoh_comlink

# Or install with pip
pip install swgoh_comlink
```

Decoding responses into typed objects with `decode_as` (see [Typed Responses](https://github.com/swgoh-utils/comlink-python/blob/main/docs/typed-responses.md)) needs the optional
`msgspec` extra: `uv add "swgoh_comlink[msgspec]"` or `pip install "swgoh_comlink[msgspec]"`.

Full documentation, including the API reference, is at
[swgoh-utils.github.io/comlink-python](https://swgoh-utils.github.io/comlink-python/).

## Synchronous Usage

Basic default usage:

```python
from swgoh_comlink import SwgohComlink

comlink = SwgohComlink()
player_data = comlink.get_player(allycode=245866537)
player_name = player_data['name']
guild_id = player_data['guildId']
guild = comlink.get_guild(guild_id=guild_id)
member_names = [member['playerName'] for member in guild['member']]
```

With a custom comlink URL:

```python
from swgoh_comlink import SwgohComlink

comlink = SwgohComlink(url='http://localhost:3500')
player_data = comlink.get_player(allycode=245866537)
```

With an external swgoh-stats service:

```python
from swgoh_comlink import SwgohComlink

comlink = SwgohComlink(url='http://localhost:3500', stats_url='http://localhost:3550')
player_data = comlink.get_player(allycode=245866537)
player_roster = player_data['rosterUnit']
roster_with_stats = comlink.get_unit_stats(player_roster)
```

With HMAC authentication:

```python
from swgoh_comlink import SwgohComlink

comlink = SwgohComlink(
    url='http://localhost:3000',
    access_key='public_key',
    secret_key='this_string_should_be_secret'
)
player_data = comlink.get_player(allycode=245866537)
```

As a context manager (auto-closes connections):

```python
from swgoh_comlink import SwgohComlink

with SwgohComlink() as comlink:
    player_data = comlink.get_player(allycode=245866537)
```

## Async Usage

The `SwgohComlinkAsync` class provides the same API with `async`/`await` support. All public methods have identical signatures to the sync client.

```python
from swgoh_comlink import SwgohComlinkAsync

async with SwgohComlinkAsync() as comlink:
    player_data = await comlink.get_player(allycode=245866537)
    player_name = player_data['name']
    guild_id = player_data['guildId']
    guild = await comlink.get_guild(guild_id=guild_id)
    member_names = [member['playerName'] for member in guild['member']]
```

Without a context manager, call `aclose()` when done:

```python
comlink = SwgohComlinkAsync()
try:
    player_data = await comlink.get_player(allycode=245866537)
finally:
    await comlink.aclose()
```

Both clients accept the same constructor parameters and support connection pooling via persistent `httpx2` clients.

## StatCalc / StatCalcAsync (Local Stat Calculator)

`StatCalc` and `StatCalcAsync` calculate unit stats and Galactic Power locally without requiring an external swgoh-stats service. `StatCalc` fetches game data synchronously on initialization; `StatCalcAsync` provides an async factory method (`await StatCalcAsync.create()`) for non-blocking initialization. Both accept pre-loaded data for offline use.

### Building game data from Comlink

Instead of downloading the published game data from GitHub, you can build game data
dynamically from a running Comlink service using `GameDataBuilder` / `GameDataBuilderAsync`:

```python
from swgoh_comlink import SwgohComlink, StatCalc, GameDataBuilder

comlink = SwgohComlink()
game_data = GameDataBuilder(comlink).build()
calc = StatCalc(game_data=game_data)
```

Async:

```python
from swgoh_comlink import SwgohComlinkAsync, StatCalcAsync, GameDataBuilderAsync

async with SwgohComlinkAsync() as comlink:
    game_data = await GameDataBuilderAsync(comlink).build()
    calc = StatCalcAsync(game_data=game_data)
```

The builder fetches only the required game data collections in a single API call
and transforms them into the format `StatCalc` expects.

### Basic usage

```python
from swgoh_comlink import SwgohComlink, StatCalc

comlink = SwgohComlink()
calc = StatCalc()  # fetches latest game data from GitHub on init

# Calculate stats for a full player roster
player = comlink.get_player(allycode=245866537)
calc.calc_roster_stats(player['rosterUnit'])

# Or calculate stats for a single character
unit = {
    "defId": "BOSSK",
    "rarity": 7,
    "level": 85,
    "gear": 13,
    "equipped": [],
    "skills": [],
}
calc.calc_char_stats(unit)
print(unit["stats"])  # final stats, mods, and GP added in-place
print(unit["gp"])     # galactic power
```

### Era units, loaned units and Overcharge

The game data `StatCalc()` downloads by default covers Overcharge, as does game data built by `GameDataBuilder` from Comlink 4.6.0 or later:

```python
from swgoh_comlink import StatCalc, SwgohComlink

comlink = SwgohComlink()
calc = StatCalc()
player = comlink.get_player(allycode=314927874)

# The roster: the player's own Era units also get stats["overcharge"]
calc.calc_player_stats(player)

# The units of Era Arena and the Coliseum: the player's own Era units, then the loaned ones
for unit in calc.calc_era_stats(player):
    print(unit["defId"], unit["loaned"], unit["stats"]["final"], unit["stats"]["overcharge"])
```

A loaned unit is not the player's roster copy of that character: the game builds it at a level of its own, without the player's gear or mods, and it is not in `rosterUnit`. Only `calc_era_stats` returns loaned units. See [Loaned units are not roster copies](https://swgoh-utils.github.io/comlink-python/api/statcalc/#loaned-units-are-not-roster-copies).

### Offline / pre-loaded game data

```python
calc = StatCalc(game_data=my_game_data_dict)
```

### Async usage (`StatCalcAsync`)

`StatCalcAsync` provides an async factory method for fetching game data without blocking the event loop. Its `acalc_char_stats`, `acalc_ship_stats`, `acalc_roster_stats`, `acalc_player_stats` and `acalc_era_stats` methods run the matching `calc_*` method on the calculator's own worker threads, so a large roster does not stall the event loop. With the GIL there is one worker, so concurrent calls on one calculator queue (see `max_workers`, `aclose()` and `aset_game_data()` in the [StatCalc API](https://swgoh-utils.github.io/comlink-python/api/statcalc/)). The inherited synchronous `calc_*` methods still work but block the loop while they run.

```python
from swgoh_comlink import SwgohComlinkAsync, StatCalcAsync

async with SwgohComlinkAsync() as comlink:
    calc = await StatCalcAsync.create()  # fetches game data from GitHub async

    player = await comlink.get_player(allycode=245866537)
    await calc.acalc_roster_stats(player['rosterUnit'])
```

With pre-loaded game data (no async fetch needed):

```python
calc = StatCalcAsync(game_data=my_game_data_dict)
```

### StatCalc / StatCalcAsync Methods

| Method | Description |
|--------|-------------|
| `calc_char_stats(unit)` | Calculate stats and GP for a single character (modifies in-place) |
| `calc_ship_stats(unit, crew)` | Calculate stats and GP for a ship with its crew |
| `calc_roster_stats(units)` | Calculate stats for all units in a roster (list or dict) |
| `calc_player_stats(players)` | Calculate stats for one or more full player payloads; the player's Era units get no GP |
| `calc_era_stats(player)` | Calculate a player's own Era units and loaned units, with Overcharge, as in Era Arena and the Coliseum |
| `calc_char_gp(char)` | Calculate GP for a character |
| `calc_ship_gp(ship, crew)` | Calculate GP for a ship |
| `set_game_data(game_data)` | Replace the game data used by the calculator |

## Parameters

Constructor parameters for `SwgohComlink` and `SwgohComlinkAsync`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `url` | `str` | `http://localhost:3000` | URL where swgoh-comlink is running |
| `stats_url` | `str` | `http://localhost:3223` | URL where swgoh-stats service is running |
| `access_key` | `str` | `None` | HMAC public key. Also reads from `COMLINK_ACCESS_KEY` env var (`ACCESS_KEY` is deprecated) |
| `secret_key` | `str` | `None` | HMAC private key. Also reads from `COMLINK_SECRET_KEY` env var (`SECRET_KEY` is deprecated) |
| `host` | `str` | `None` | Server hostname (overrides `url` and `stats_url`) |
| `port` | `int` | `None` | Comlink TCP port. With `host` it defaults to `3000`; without `host` it replaces the port in `url` |
| `stats_port` | `int` | `None` | Stats service TCP port. With `host` it defaults to `3223`; without `host` it replaces the port in `stats_url` |
| `verify_ssl` | `bool` | `True` | Enable TLS certificate verification |
| `version_cache_ttl` | `float` | `3600` | Seconds to cache game/localization versions from `/metadata` (see below) |
| `retry` | `RetryPolicy` | `None` | Keyword-only. Retry rate refusals and HTTP 503, and optionally pace calls. `None` makes one attempt per call (see [Retries and Rate Limits](https://github.com/swgoh-utils/comlink-python/blob/main/docs/retries.md)) |
| `max_response_bytes` | `int` | `None` | Keyword-only. Largest decoded response body accepted from any endpoint except `/data`. `None` means no limit |
| `max_game_data_bytes` | `int` | `None` | Keyword-only. The same limit for `/data` (`get_game_data()`) |
| `timeout` | `float` or `httpx2.Timeout` | `None` | Keyword-only. Timeout for every endpoint except `/data`. `None` means 120 s. A number applies to each phase (connect, send, read) on its own |
| `game_data_timeout` | `float` or `httpx2.Timeout` | `None` | Keyword-only. The same for `/data`. `None` means 300 s |
| `limits` | `httpx2.Limits` | `None` | Keyword-only. Connection pool limits for both underlying clients. `None` keeps the httpx2 defaults: 100 connections, 20 kept alive, idle ones closed after 5 s |

`url` must be an `http` or `https` URL with a host; anything else raises `SwgohComlinkValueError` when the client is built.
The [Configuration guide](https://github.com/swgoh-utils/comlink-python/blob/main/docs/configuration.md) covers how
`url`, `host` and the ports combine, the environment variables, timeouts and the pool limits.

### Version caching

Calls to `/data` and `/localization` require the current `latestGamedataVersion` /
`latestLocalizationBundleVersion` values from the `/metadata` endpoint. When you call
`get_game_data()`, `get_localization()`, or `get_latest_game_data_version()` without an explicit
version, the client fetches these values once and caches them on the instance for
`version_cache_ttl` seconds (default: 1 hour), instead of making a fresh `/metadata` request every
time.

- Pass `version_cache_ttl=0` to disable caching (the pre-v2.3 behavior), or `math.inf` to cache
  for the client's lifetime.
- Explicit `version=` / `localization_id=` arguments always bypass the cache.
- Call `invalidate_version_cache()` or `get_latest_game_data_version(refresh=True)` to force a
  re-fetch, e.g. right after a game update lands.
- A successful `get_game_metadata()` call also refreshes the cache opportunistically.

### Enums caching

`get_enums()` caches its response on the instance as `enums`, together with the game data version
it was fetched under as `enums_version`. Later calls return the cached response while that version
is unchanged, and fetch the enums again once it changes. The version check goes through the version
cache above, so it usually makes no request.

- `get_enums(refresh=True)` fetches the version and the enums again.
- `enums_cache` returns both as one `CachedEnums` record (`.enums`, `.version`). Read it instead of
  the two attributes when they must match while another thread may be refreshing them.
- When the version cannot be determined (for example `/metadata` fails), the enums are fetched and
  returned without being cached.
- The cached response is shared: copy it before changing it.

## Available Methods

Methods available on both `SwgohComlink` and `SwgohComlinkAsync` (async methods use `await`). `decode_as` is
keyword-only and optional; see
[Typed Responses](https://github.com/swgoh-utils/comlink-python/blob/main/docs/typed-responses.md):

| Method | Description |
|--------|-------------|
| `get_player(allycode, player_id, enums, *, decode_as)` | Get player data by allycode or player ID |
| `get_player_arena(allycode, player_id, player_details_only, enums, *, decode_as)` | Get player arena profile |
| `get_guild(guild_id, include_recent_guild_activity_info, enums, *, decode_as)` | Get guild data by guild ID |
| `get_guilds_by_name(name, start_index, count, enums, *, decode_as)` | Search guilds by name |
| `get_guilds_by_criteria(search_criteria, start_index, count, enums, *, decode_as)` | Search guilds by criteria |
| `get_game_data(version, include_pve_units, request_segment, enums, items, device_platform, *, strip_empty, decode_as)` | Get game data collections (select them with `items=DataItems...`; `strip_empty=True` drops the empty ones) |
| `get_game_metadata(client_specs, enums, *, decode_as)` | Get current game and localization versions |
| `get_localization(localization_id, locale, unzip, enums, *, decode_as)` | Get localization bundles |
| `get_enums(refresh, *, decode_as)` | Get game data enums (cached per game data version) |
| `get_events(enums, *, decode_as)` | Get current game events |
| `get_leaderboard(leaderboard_type, *, league, division, ..., decode_as)` | Get GAC leaderboard data |
| `get_guild_leaderboard(leaderboard_id, count, enums, *, decode_as)` | Get guild leaderboard data |
| `get_unit_stats(request_payload, flags, language, *, decode_as)` | Calculate unit stats via swgoh-stats |
| `get_latest_game_data_version(refresh)` | Get latest game data and language versions (cached) |
| `invalidate_version_cache()` | Discard cached versions so the next lookup re-fetches `/metadata` |
| `get_name_spaces(only_compatible, enums)` | **Deprecated.** Comlink no longer has this route, so it answers HTTP 404. Warns, and is removed in v3 |
| `get_segmented_content(content_name_space, accept_language, enums, *, decode_as)` | Retrieve segmented content |
| `get_livez()` | Check that Comlink is alive (`{"status": "ok"}`). One attempt, never retried |
| `get_readyz()` | Check that Comlink is ready to answer game requests. One attempt, never retried |

`swgoh_comlink.__version__` holds the installed version (`swgoh_comlink.version` is the same value).

## Retries and Rate Limits

By default a client makes one attempt per call. Pass `retry=RetryPolicy(...)` to retry rate refusals and
HTTP 503, optionally retry failures to connect, and space calls to one endpoint so a burst stays under the game's
limit. See [Retries and Rate Limits](https://github.com/swgoh-utils/comlink-python/blob/main/docs/retries.md).

```python
from swgoh_comlink import RetryPolicy, SwgohComlink

comlink = SwgohComlink(retry=RetryPolicy(attempts=5, min_interval=0.4))
```

## Typed Responses

Eleven methods have a response class, among them `get_player()`, `get_guild()`, `get_player_arena()`, `get_events()`
and `get_game_data()`. Each class is a `TypedDict` in `swgoh_comlink.wire` and a model of the same name in
`swgoh_comlink.models`.

Each of them returns a dictionary described by its `wire` class, so an editor completes its keys and a type checker
catches a misspelled one:

```python
from swgoh_comlink import SwgohComlink, wire


def seven_star_count(player: wire.PlayerProfile) -> int:
    return sum(unit["currentRarity"] == 7 for unit in player["rosterUnit"])


with SwgohComlink() as comlink:
    print(seven_star_count(comlink.get_player(allycode=245866537)))
    print(len(comlink.get_events()["gameEvent"]))
```

Nothing changes at runtime, but a type checker may now report code that worked before. A function of yours annotated
`dict[str, Any]` does not accept a `TypedDict`, and a nested object such as `guild["profile"]` can be `None`. The
library's own helpers and `StatCalc` accept the typed values. See
[If your type checker now reports errors](https://github.com/swgoh-utils/comlink-python/blob/main/docs/typed-responses.md#if-your-type-checker-now-reports-errors).

All eleven also take `decode_as`, which decodes the response
into an instance of the method's class from `swgoh_comlink.models`, or of a type of your own that declares only the
fields you read. It needs the optional `msgspec` extra, `pip install "swgoh_comlink[msgspec]"`:

```python
from swgoh_comlink import SwgohComlink, models

with SwgohComlink() as comlink:
    player = comlink.get_player(allycode=245866537, decode_as=models.PlayerProfile)
    events = comlink.get_events(decode_as=models.Events)

print(player.name, len(player.roster_unit), len(events.game_event))
```

The generated classes describe the default `enums=False`: decoding an `enums=True` response into one raises
`SwgohComlinkDecodeError`. `get_localization()`, `get_enums()` and `get_unit_stats()` have no class but take
`decode_as` with a type you name. `get_name_spaces()`, `get_livez()`, `get_readyz()` and
`get_latest_game_data_version()` do not take `decode_as`.

The [Typed Responses](https://github.com/swgoh-utils/comlink-python/blob/main/docs/typed-responses.md) guide lists the class for each method, shows how to declare your own types, and
covers the errors `decode_as` can raise. [Why Switch to Typed Responses?](https://github.com/swgoh-utils/comlink-python/blob/main/docs/why-typed-responses.md)
gives the reasons to use them and what they cost.

## Error Handling

Every error the clients raise is a `SwgohComlinkException`. Network failures raise `SwgohComlinkTransportError` or one
of its subclasses, which tell a request that was never sent (`SwgohComlinkConnectionError`) from one that may have
reached Comlink (`SwgohComlinkTimeoutError`); HTTP errors raise `SwgohComlinkHTTPError` or a subclass. All of them can
be imported from `swgoh_comlink`. See [Errors](https://github.com/swgoh-utils/comlink-python/blob/main/docs/errors.md).

## Examples

The [`examples/`](https://github.com/swgoh-utils/comlink-python/tree/main/examples) directory contains runnable scripts for common tasks using both the sync and async clients.

### Synchronous ([`examples/Sync/`](https://github.com/swgoh-utils/comlink-python/tree/main/examples/Sync))

| Script | Description |
|--------|-------------|
| [`get_player.py`](https://github.com/swgoh-utils/comlink-python/blob/main/examples/Sync/get_player.py) | Get a player's full profile including roster |
| [`get_guild.py`](https://github.com/swgoh-utils/comlink-python/blob/main/examples/Sync/get_guild.py) | Look up guild info from a player's ally code |
| [`get_events.py`](https://github.com/swgoh-utils/comlink-python/blob/main/examples/Sync/get_events.py) | Retrieve current game events with timestamps |
| [`get_game_data.py`](https://github.com/swgoh-utils/comlink-python/blob/main/examples/Sync/get_game_data.py) | Retrieve game data collections |
| [`get_gac_leaderboard.py`](https://github.com/swgoh-utils/comlink-python/blob/main/examples/Sync/get_gac_leaderboard.py) | Get GAC leaderboard data |
| [`get_gac_brackets.py`](https://github.com/swgoh-utils/comlink-python/blob/main/examples/Sync/get_gac_brackets.py) | Scan GAC brackets and search for a player |
| [`calc_stats_local.py`](https://github.com/swgoh-utils/comlink-python/blob/main/examples/Sync/calc_stats_local.py) | Calculate character stats locally with `StatCalc` |
| [`calc_datacron_stats.py`](https://github.com/swgoh-utils/comlink-python/blob/main/examples/Sync/calc_datacron_stats.py) | Apply a datacron to a roster and combine it with `final` stats |
| [`calc_era_stats.py`](https://github.com/swgoh-utils/comlink-python/blob/main/examples/Sync/calc_era_stats.py) | Calculate a player's own Era units and loaned units with Overcharge |
| [`search_for_guilds.py`](https://github.com/swgoh-utils/comlink-python/blob/main/examples/Sync/search_for_guilds.py) | Search for guilds by name or criteria |
| [`typed_responses.py`](https://github.com/swgoh-utils/comlink-python/blob/main/examples/Sync/typed_responses.py) | Read responses as typed dictionaries, generated models or your own types |
| [`guild_omicron_breakdown.py`](https://github.com/swgoh-utils/comlink-python/blob/main/examples/Sync/guild_omicron_breakdown.py) | Report omicron adoption across a guild by game mode |

### Asynchronous ([`examples/Async/`](https://github.com/swgoh-utils/comlink-python/tree/main/examples/Async))

| Script | Description |
|--------|-------------|
| [`get_player.py`](https://github.com/swgoh-utils/comlink-python/blob/main/examples/Async/get_player.py) | Get a player's full profile using `await` |
| [`concurrent_requests.py`](https://github.com/swgoh-utils/comlink-python/blob/main/examples/Async/concurrent_requests.py) | Fetch multiple players in parallel with `asyncio.gather()` |
| [`streaming_guild_roster.py`](https://github.com/swgoh-utils/comlink-python/blob/main/examples/Async/streaming_guild_roster.py) | Fetch all guild members concurrently with `asyncio.TaskGroup` |
| [`streaming_guild_roster_advanced.py`](https://github.com/swgoh-utils/comlink-python/blob/main/examples/Async/streaming_guild_roster_advanced.py) | Production-quality guild roster fetch with CLI args and retry logic |
| [`typed_responses.py`](https://github.com/swgoh-utils/comlink-python/blob/main/examples/Async/typed_responses.py) | Read responses as typed dictionaries, generated models or your own types |
| [`guild_omicron_breakdown.py`](https://github.com/swgoh-utils/comlink-python/blob/main/examples/Async/guild_omicron_breakdown.py) | Report omicron adoption across a guild, fetching member profiles concurrently |
| [`calc_stats_local.py`](https://github.com/swgoh-utils/comlink-python/blob/main/examples/Async/calc_stats_local.py) | Calculate character stats locally with `StatCalcAsync` |
| [`calc_datacron_stats.py`](https://github.com/swgoh-utils/comlink-python/blob/main/examples/Async/calc_datacron_stats.py) | Apply a datacron to a roster and combine it with `final` stats |
| [`calc_era_stats.py`](https://github.com/swgoh-utils/comlink-python/blob/main/examples/Async/calc_era_stats.py) | Calculate a player's own Era units and loaned units with Overcharge |

See the [full examples listing](https://github.com/swgoh-utils/comlink-python/blob/main/examples/README.md) for all available scripts and usage details.

## Logging

Logging is handled by the [python logging module](https://docs.python.org/3/library/logging.html). The library follows Python best practice by attaching only a `NullHandler` — no output is produced unless your application configures logging.

For details on enabling and customizing log output, see [docs/logging.md](https://github.com/swgoh-utils/comlink-python/blob/main/docs/logging.md).

## Upgrading to v2.10

v2.10 runs on [httpx2](https://github.com/pydantic/httpx2), Pydantic's maintained fork of `httpx`, instead of `httpx`. Most code needs no changes. If you pass `limits=`, use the HTTP objects directly, configure the `httpx` loggers, or run without OS CA certificates, see [v2.10: httpx2 replaces httpx](https://github.com/swgoh-utils/comlink-python/blob/main/docs/migration.md#11-v210-httpx2-replaces-httpx). The legacy `httpx` package still works until v3 through the deprecated `swgoh_comlink[httpx]` extra.

## Migrating from v1.x

v2 replaced `requests` with `httpx` (`httpx2` since v2.10) and changed how logging is configured. If you are upgrading from a previous version, see the [Migration Guide](https://github.com/swgoh-utils/comlink-python/blob/main/docs/migration.md) for a walkthrough of required changes:

- Replace `requests` with `httpx2` in your dependencies
- Update `except requests.RequestException` to `except SwgohComlinkException` (network errors are wrapped in it)
- Update any `get_logger(log_level=...)` calls — configure logging via the standard `logging` module instead
- Use a context manager (`with SwgohComlink() ...`) or call `close()` to release connections

## Test Configuration

Integration tests are opt-in and require a running comlink service:

```bash
# Run integration tests (requires comlink on localhost:3000)
RUN_INTEGRATION_TESTS=1 uv run pytest tests/integration/ -v

# Run with HMAC tests (requires comlink-hmac on localhost:3001)
HMAC_ACCESS_KEY=your_key HMAC_SECRET_KEY=your_secret \
  RUN_INTEGRATION_TESTS=1 uv run pytest tests/integration/ -v
```

HMAC tests are automatically skipped when `HMAC_ACCESS_KEY` and `HMAC_SECRET_KEY` environment variables are not set.

See the online [wiki](https://github.com/swgoh-utils/swgoh-comlink/wiki) for more information.

## Support

Usage questions are best asked in the [Discord server](https://discord.gg/6PBfG5MzR3). Bugs and feature requests
go in [GitHub issues](https://github.com/swgoh-utils/comlink-python/issues/new/choose). See [SUPPORT.md](https://github.com/swgoh-utils/comlink-python/blob/main/SUPPORT.md)
for where to report what.

## Contributing

Contributions are welcome! See [CONTRIBUTING.md](https://github.com/swgoh-utils/comlink-python/blob/main/CONTRIBUTING.md) for the development setup, workflow, and
conventions. This project follows a [Code of Conduct](https://github.com/swgoh-utils/comlink-python/blob/main/CODE_OF_CONDUCT.md).

## Security

Please report security vulnerabilities privately as described in [SECURITY.md](https://github.com/swgoh-utils/comlink-python/blob/main/SECURITY.md), not in public issues.

## License

Released under the [MIT License](https://github.com/swgoh-utils/comlink-python/blob/main/LICENSE).
