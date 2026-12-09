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
from swgoh_comlink import SwgohComlink, StatCalc

comlink = SwgohComlink(url="http://localhost:3000")
calc = StatCalc()
```

Asynchronous:

```python
from swgoh_comlink import SwgohComlinkAsync, StatCalcAsync

async with SwgohComlinkAsync(host="127.0.0.1", port=3000) as comlink:
    calc = await StatCalcAsync.create()
    player = await comlink.get_player(allycode=245866537)
```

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
