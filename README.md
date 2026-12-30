# comlink-python

[![CI](https://github.com/swgoh-utils/comlink-python/actions/workflows/ci.yml/badge.svg)](https://github.com/swgoh-utils/comlink-python/actions/workflows/ci.yml)
[![PyPI version](https://badge.fury.io/py/swgoh-comlink.svg)](https://pypi.org/project/swgoh-comlink/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Docs](https://img.shields.io/badge/docs-mkdocs-blue.svg)](https://swgoh-utils.github.io/comlink-python/latest/)
[![Coverage](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fswgoh-utils%2Fcomlink-python%2Fbadges%2Fcoverage.json)](https://github.com/swgoh-utils/comlink-python/actions/workflows/ci.yml?query=branch%3Adevelop)

A Python client for [swgoh-comlink](https://github.com/swgoh-utils/swgoh-comlink), the self-hosted service that
reads the Star Wars: Galaxy of Heroes game APIs. It also calculates unit stats locally and ships helpers for the
data Comlink returns.

- **Sync and async clients**, `SwgohComlink` and `SwgohComlinkAsync`, with the same methods and arguments.
- **`StatCalc`** for unit stats and Galactic Power, calculated in your process with no separate stats service.
- **Helpers** for GAC, guilds, Territory Battles, Conquest, omicrons, upgrade costs, mods, events and localization.
- **Typed responses**: typed dictionaries by default, or models through `decode_as`.
- **Retries, pacing, timeouts and size limits**, and a distinct exception for each kind of failure.

Full documentation, including the API reference:
[swgoh-utils.github.io/comlink-python](https://swgoh-utils.github.io/comlink-python/latest/).

## Requirements

- **Python 3.11 or higher.** Free-threaded CPython builds are supported as beta; see
  [Threads and Event Loops](https://swgoh-utils.github.io/comlink-python/latest/thread-safety/).
- **A running swgoh-comlink service** that the client can reach. To start one locally with Docker:

  ```bash
  docker run -d --name swgoh-comlink -p 3000:3000 \
    -e APP_NAME=my-comlink -e PORT=3000 \
    ghcr.io/swgoh-utils/swgoh-comlink:latest
  ```

  Comlink's [Getting Started](https://github.com/swgoh-utils/swgoh-comlink/wiki/Getting-Started) page covers the
  other ways to run it. `StatCalc` alone does not need the service.

## Installation

```bash
# Add to a uv-managed project
uv add swgoh_comlink

# Or install with pip
pip install swgoh_comlink
```

`decode_as` needs the optional `msgspec` extra: `uv add "swgoh_comlink[msgspec]"` or
`pip install "swgoh_comlink[msgspec]"`.

## Quick start

Synchronous:

```python
from swgoh_comlink import SwgohComlink

with SwgohComlink() as comlink:  # http://localhost:3000 unless you pass url=
    player = comlink.get_player(allycode=245866537)
    guild = comlink.get_guild(guild_id=player["guildId"], include_recent_guild_activity_info=True)

print(player["name"], "plays with", [member["playerName"] for member in guild["member"]])
```

Asynchronous, with the same methods awaited:

```python
import asyncio

from swgoh_comlink import SwgohComlinkAsync


async def main() -> None:
    async with SwgohComlinkAsync() as comlink:
        player, events = await asyncio.gather(
            comlink.get_player(allycode=245866537),
            comlink.get_events(),
        )
    print(player["name"], len(events["gameEvent"]), "game events")


asyncio.run(main())
```

Connecting to a Comlink elsewhere, with HMAC signing and retries:

```python
from swgoh_comlink import RetryPolicy, SwgohComlink

comlink = SwgohComlink(
    url="https://comlink.example.com",
    access_key="public_key",        # or the COMLINK_ACCESS_KEY environment variable
    secret_key="keep_this_secret",  # or the COMLINK_SECRET_KEY environment variable
    retry=RetryPolicy(attempts=5, min_interval=0.4),
)
```

A client holds a connection pool. Use it as a context manager, or call `close()` (`await aclose()` on the async
client) when you are done. The
[Configuration guide](https://swgoh-utils.github.io/comlink-python/latest/configuration/) lists every constructor
argument.

## What's included

| Area | What you get | Documentation |
|------|--------------|---------------|
| Clients | Players, arena profiles, guilds and guild search, game data, localization, events, GAC and guild leaderboards, health checks | [SwgohComlink](https://swgoh-utils.github.io/comlink-python/latest/api/comlink/), [SwgohComlinkAsync](https://swgoh-utils.github.io/comlink-python/latest/api/async/) |
| Configuration | `url` or `host` and ports, HMAC keys and their environment variables, timeouts, response size limits, connection pool limits | [Configuration](https://swgoh-utils.github.io/comlink-python/latest/configuration/) |
| Retries and pacing | `RetryPolicy` retries rate refusals and HTTP 503, and spaces calls to one endpoint | [Retries and Rate Limits](https://swgoh-utils.github.io/comlink-python/latest/retries/) |
| Errors | Everything raised is a `SwgohComlinkException`, with subclasses that tell a request that was never sent from one that may have arrived | [Errors](https://swgoh-utils.github.io/comlink-python/latest/errors/), [Exceptions](https://swgoh-utils.github.io/comlink-python/latest/api/exceptions/) |
| Game data | Fetch only the collections you need with `DataItems`; the version and enums caches; localization bundles | [Fetching Game Data](https://swgoh-utils.github.io/comlink-python/latest/game-data/) |
| Stat calculation | `StatCalc` and `StatCalcAsync`: stats and GP for characters, ships, rosters and players, with datacrons, Era units and Overcharge. `GameDataBuilder` builds their game data from Comlink | [StatCalc](https://swgoh-utils.github.io/comlink-python/latest/api/statcalc/) |
| Helpers | GAC brackets, guild members and activity, Territory Battle definitions, Conquest feats, omicron breakdowns, upgrade costs, mod catalog, event schedule, localization parsing, constants | [Helpers](https://swgoh-utils.github.io/comlink-python/latest/api/helpers/) |
| Typed responses | A `TypedDict` for each response in `swgoh_comlink.wire`, and `decode_as` to get a model from `swgoh_comlink.models` or a type of your own | [Typed Responses](https://swgoh-utils.github.io/comlink-python/latest/typed-responses/), [Why switch?](https://swgoh-utils.github.io/comlink-python/latest/why-typed-responses/), [Models](https://swgoh-utils.github.io/comlink-python/latest/api/models/) |
| Logging | Standard `logging`, silent until your application configures it | [Logging](https://swgoh-utils.github.io/comlink-python/latest/logging/) |
| Concurrency | What you can share between threads and tasks | [Threads and Event Loops](https://swgoh-utils.github.io/comlink-python/latest/thread-safety/) |
| Migration checker | `swgoh-migrate` scans your code for names and calls that are deprecated or changed | [Deprecations](https://swgoh-utils.github.io/comlink-python/latest/deprecations/#finding-them-with-swgoh-migrate) |

## Client methods

Both clients have the same methods; on `SwgohComlinkAsync` they are awaited. The API reference linked above has
the full signatures.

| Method | Returns |
|--------|---------|
| `get_player()` | A player's profile and roster, by ally code or player ID |
| `get_player_arena()` | A player's arena profile |
| `get_guild()` | A guild, by guild ID. Pass `include_recent_guild_activity_info=True` for member names and activity |
| `get_guilds_by_name()`, `get_guilds_by_criteria()` | Guild search results |
| `get_game_data()` | Game data collections. Select them with `items=DataItems...` |
| `get_game_metadata()`, `get_latest_game_data_version()` | The current game data and localization versions |
| `get_localization()` | Localization bundles |
| `get_enums()` | The game's enums, cached per game data version |
| `get_events()` | Current and scheduled game events |
| `get_leaderboard()`, `get_guild_leaderboard()` | GAC and guild leaderboards |
| `get_segmented_content()` | Segmented content |
| `get_unit_stats()` | Stats from an external swgoh-stats service. `StatCalc` is the recommended replacement; see [Choosing a Stats Method](https://swgoh-utils.github.io/comlink-python/latest/#choosing-a-stats-method) |
| `get_livez()`, `get_readyz()` | Whether Comlink is alive and ready |
| `invalidate_version_cache()` | Nothing. Makes the next version lookup fetch `/metadata` again |

`get_name_spaces()` is deprecated and removed in v3. `swgoh_comlink.__version__` holds the installed version.

## Local stats with StatCalc

```python
from swgoh_comlink import StatCalc, SwgohComlink

calc = StatCalc()  # downloads the current game data from GitHub

with SwgohComlink() as comlink:
    player = comlink.get_player(allycode=245866537)

calculated = calc.calc_player_stats(player)  # adds "stats" and "gp" to every unit
print(player["name"], sum(unit.get("gp", 0) for unit in calculated["rosterUnit"]))
```

- **Async:** `calc = await StatCalcAsync.create()`, then the `acalc_*` methods, which keep the event loop free.
  See [Async Usage](https://swgoh-utils.github.io/comlink-python/latest/api/statcalc/#async-usage-statcalcasync).
- **Game data from Comlink instead of GitHub:** `StatCalc(game_data=GameDataBuilder(comlink).build())`. A dictionary
  you loaded yourself works the same way, for offline use. See
  [GameDataBuilder](https://swgoh-utils.github.io/comlink-python/latest/api/statcalc/#gamedatabuilder-gamedatabuilderasync).
- **Datacrons:** `calc.calc_player_stats(player, datacron_id=...)` adds a `datacron` stat bucket. See
  [Apply a datacron](https://swgoh-utils.github.io/comlink-python/latest/api/statcalc/#apply-a-datacron).
- **Era units and Overcharge:** `calc.calc_era_stats(player)` returns the player's own Era units and the loaned
  ones. See [Era units and Overcharge](https://swgoh-utils.github.io/comlink-python/latest/api/statcalc/#era-units-and-overcharge).

## Helpers

`swgoh_comlink.helpers` turns raw responses into answers. Helpers that make requests take a client; helpers that
read game data take the collections they need.

```python
from swgoh_comlink import SwgohComlink
from swgoh_comlink.helpers import DataItems, get_guild_members, get_playable_units

with SwgohComlink() as comlink:
    members = get_guild_members(comlink, allycode=245866537)
    units = comlink.get_game_data(items=DataItems.UNITS)["units"]

print(len(members), "guild members,", len(get_playable_units(units)), "playable units")
```

The [Helpers API](https://swgoh-utils.github.io/comlink-python/latest/api/helpers/) documents every helper, and
[Which collections each helper needs](https://swgoh-utils.github.io/comlink-python/latest/game-data/#which-collections-each-helper-needs)
lists what to request for each one.

## Typed responses

Eleven methods return a dictionary described by a `TypedDict` in `swgoh_comlink.wire`, so an editor completes its
keys and a type checker catches a misspelled one. Nothing changes at runtime. With the `msgspec` extra installed,
`decode_as` returns an object instead:

```python
from swgoh_comlink import SwgohComlink, models

with SwgohComlink() as comlink:
    player = comlink.get_player(allycode=245866537, decode_as=models.PlayerProfile)

print(player.name, len(player.roster_unit))
```

See [Typed Responses](https://swgoh-utils.github.io/comlink-python/latest/typed-responses/), including
[what to do if your type checker now reports errors](https://swgoh-utils.github.io/comlink-python/latest/typed-responses/#if-your-type-checker-now-reports-errors).

## Examples

Runnable scripts for both clients are in
[`examples/Sync/`](https://github.com/swgoh-utils/comlink-python/tree/main/examples/Sync) and
[`examples/Async/`](https://github.com/swgoh-utils/comlink-python/tree/main/examples/Async). They cover players,
guilds, guild search, events, game data, localization, GAC brackets and leaderboards, local stats with datacrons
and Era units, typed responses, concurrent guild roster fetches and a guild omicron report. The
[Examples](https://swgoh-utils.github.io/comlink-python/latest/examples/) page describes each one.

## Upgrading

Check your code for anything deprecated or changed before you upgrade:

```bash
swgoh-migrate /path/to/your/project
```

- **To v2.10 or later:** the library runs on [httpx2](https://github.com/pydantic/httpx2) instead of `httpx`. Most
  code needs no changes; see
  [Upgrading to 2.10](https://swgoh-utils.github.io/comlink-python/latest/migration/#upgrading-to-210).
- **From v1.x:** `requests` was replaced, errors are raised as `SwgohComlinkException`, logging is configured
  through the standard `logging` module, and clients should be closed. The
  [Migration Guide](https://swgoh-utils.github.io/comlink-python/latest/migration/) walks through each change.
- **Before v3:** [Deprecations](https://swgoh-utils.github.io/comlink-python/latest/deprecations/) lists what v3
  removes.

The [changelog](https://github.com/swgoh-utils/comlink-python/blob/main/CHANGELOG.md) lists every release.

## Support

Usage questions are best asked in the [Discord server](https://discord.gg/6PBfG5MzR3). Bugs and feature requests
go in [GitHub issues](https://github.com/swgoh-utils/comlink-python/issues/new/choose). See
[SUPPORT.md](https://github.com/swgoh-utils/comlink-python/blob/main/SUPPORT.md) for where to report what.

## Contributing

Contributions are welcome. [CONTRIBUTING.md](https://github.com/swgoh-utils/comlink-python/blob/main/CONTRIBUTING.md)
covers the development setup, workflow and conventions. This project follows a
[Code of Conduct](https://github.com/swgoh-utils/comlink-python/blob/main/CODE_OF_CONDUCT.md).

Integration tests are opt-in and need a running Comlink on `localhost:3000`:

```bash
RUN_INTEGRATION_TESTS=1 uv run pytest tests/integration/ -v
```

The HMAC tests also need a signing Comlink on `localhost:3001` and the `HMAC_ACCESS_KEY` and `HMAC_SECRET_KEY`
environment variables. They are skipped when those are not set.

## Security

Please report security vulnerabilities privately as described in
[SECURITY.md](https://github.com/swgoh-utils/comlink-python/blob/main/SECURITY.md), not in public issues.

## License

Released under the [MIT License](https://github.com/swgoh-utils/comlink-python/blob/main/LICENSE).
