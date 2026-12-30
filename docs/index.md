# SwgohComlink

This project provides:

- `SwgohComlink` for synchronous network calls to a running `swgoh-comlink` service.
- `SwgohComlinkAsync` for asynchronous (`async`/`await`) network calls to the same service.
- `StatCalc` / `StatCalcAsync` for local stat and GP calculation for game units.
- `GameDataBuilder` / `GameDataBuilderAsync` for building StatCalc game data dynamically from Comlink.
- [Helpers](api/helpers.md) — utility functions, constants, localization parsing, and data structures for working with game data.
- [Exceptions](api/exceptions.md) — every error the library raises is a `SwgohComlinkException`: argument errors, HTTP errors (rate limit, unavailable, rejected request), network failures (connection, timeout) and decode errors. [Errors](errors.md) explains which to catch and when a request is safe to repeat.

Both `SwgohComlink` and `SwgohComlinkAsync` share the same constructor parameters and public methods. The async client uses `await` for all requests and should be used inside an `async with` context manager.

The library requires Python 3.11 or higher. Free-threaded CPython builds are supported as beta: the test suite runs on 3.14t, and [Threads and Event Loops](thread-safety.md) lists what you can share between threads.

For runnable code samples covering common tasks, see the [Examples](examples.md) page.

## Guides

- [Configuration](configuration.md) — every constructor argument, the environment variables, URLs, timeouts and the connection pool.
- [Retries and Rate Limits](retries.md) — what `RetryPolicy` retries, how it waits and paces, and a policy to start from.
- [Errors](errors.md) — the exception tree, what each class means, and how to handle them.
- [Fetching Game Data](game-data.md) — what a full fetch costs, and how to ask for less.
- [Typed Responses](typed-responses.md) — typed dictionaries, and `decode_as` to get models or your own types back from any method that has a response class. [Why Switch to Typed Responses?](why-typed-responses.md) gives the reasons and the costs, and the [Models API](api/models.md) lists every generated class.
- [Logging](logging.md) — enabling and shaping the library's log output.
- [Threads and Event Loops](thread-safety.md) — what you can share between threads and tasks.
- [Examples](examples.md) — runnable scripts for common tasks.
- [Migration Guide](migration.md), including [Upgrading to 2.10](migration.md#upgrading-to-210), and [Deprecations](deprecations.md).

Similarly, `StatCalcAsync` provides an async factory method for non-blocking game data initialization, while inheriting all calculation methods from `StatCalc`.

## Quick Start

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
client) when you are done. The [Configuration guide](configuration.md) lists every constructor argument.

If Comlink runs on another machine, reach it over `https` or a private network you trust,
such as a VPN or an SSH tunnel. HMAC signing (`access_key`/`secret_key`) proves who sent a
request, but over plain `http` it does not stop anyone on the network path from altering
responses or replaying signed requests. The client logs a warning when it signs requests sent
over plain `http` to a host other than `localhost`, `127.0.0.0/8` or `::1`; it still connects.

## Choosing a Stats Method

`SwgohComlink.get_unit_stats()` and `StatCalc.calc_player_stats()` are similar in outcome but different in execution model:

- `SwgohComlink.get_unit_stats()` calls an external `swgoh-stats` service over HTTP (`stats_url`). This legacy method relies on the use of a separate StatCalc Docker container.
- `StatCalc.calc_player_stats()` runs calculations locally in-process using Python game data. It does not require the separate StatCalc Docker container. This is the recommended method.

Use `get_unit_stats()` when you already operate against hosted comlink/stat services.
Use `StatCalc.calc_player_stats()` when you want local/offline control and no dependency on a separate stats container.

Both methods can be used in parallel, allowing for validation of results while migrating from the legacy approach to the native Python approach.
