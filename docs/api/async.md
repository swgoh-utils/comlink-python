# SwgohComlinkAsync API

`SwgohComlinkAsync` provides the same API as [`SwgohComlink`](comlink.md) with
`async`/`await` support. All public methods have identical signatures — just
add `await` to each call.

## Quick Start

```python
from swgoh_comlink import SwgohComlinkAsync

async with SwgohComlinkAsync() as comlink:
    player = await comlink.get_player(allycode=245866537)
    guild = await comlink.get_guild(guild_id=player["guildId"])
```

Without a context manager, call `aclose()` when done:

```python
comlink = SwgohComlinkAsync()
try:
    player = await comlink.get_player(allycode=245866537)
finally:
    await comlink.aclose()
```

## Connecting to Comlink

`SwgohComlinkAsync` takes the same constructor arguments as the synchronous
client: `url` or `host`/`port` to choose the service, and `access_key`/
`secret_key` (or the `COMLINK_ACCESS_KEY`/`COMLINK_SECRET_KEY` environment variables) for HMAC
signing. See [Connecting to Comlink](comlink.md#connecting-to-comlink).

```python
async with SwgohComlinkAsync(host="192.168.1.10", port=3000) as comlink:
    ...
```

## Handling Errors

Failed calls raise the same [typed HTTP errors](exceptions.md#http-errors) as
the synchronous client.

## Limiting Response Size

`max_response_bytes` and `max_game_data_bytes` work as in the synchronous
client; see [Limiting Response Size](comlink.md#limiting-response-size).

## Retries and Pacing

The `retry` argument takes the same [`RetryPolicy`](comlink.md#retries-and-pacing)
as the synchronous client. Waits use `asyncio.sleep`, so they do not block the
event loop. Pacing and the hold after a rate refusal apply across concurrent
tasks on one client, and the tasks start in the order they asked. A task
cancelled while it waits gives its slot back, so cancelling a batch does not
delay the calls that follow it:

```python
import asyncio

from swgoh_comlink import RetryPolicy, SwgohComlinkAsync

async with SwgohComlinkAsync(retry=RetryPolicy(min_interval=0.4)) as comlink:
    players = await asyncio.gather(*(comlink.get_player(allycode=code) for code in allycodes))
```

## Stat Calculation

For local stat calculation in async code, use `StatCalcAsync`. It fetches game
data without blocking the event loop, and its `acalc_*` methods run the
calculation in a worker thread:

```python
from swgoh_comlink import StatCalcAsync, SwgohComlinkAsync

async with SwgohComlinkAsync() as comlink:
    calc = await StatCalcAsync.create()
    player = await comlink.get_player(allycode=245866537)
    await calc.acalc_roster_stats(player["rosterUnit"])
```

See the [StatCalc API](statcalc.md) for full details.

## Event Loops and Threads

Use one `SwgohComlinkAsync` from one event loop only; tasks on that loop can
share it. See [Threads and Event Loops](../thread-safety.md).

## API Reference

::: swgoh_comlink.swgoh_comlink_async.SwgohComlinkAsync
    options:
      show_root_heading: true
      show_root_full_path: false
      show_if_no_docstring: false
