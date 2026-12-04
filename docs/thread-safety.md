# Threads and Event Loops

This page lists which objects you can share between threads, and what you must
not do while sharing them. It applies to every supported Python version,
including the free-threaded builds (3.13t and 3.14t): the shared state is
guarded by locks, not by the GIL.

| Object | Share between threads? |
|--------|------------------------|
| `SwgohComlink` | Yes |
| `SwgohComlinkAsync` | No: one instance per event loop |
| `StatCalc` / `StatCalcAsync` | Yes, but not the same unit or player at once. `StatCalcAsync` is not tied to a loop |
| The dict from `get_enums()` | Read it only; copy it before changing it |

## SwgohComlink

One `SwgohComlink` can serve many threads, for example the workers of a
`ThreadPoolExecutor`:

```python
from concurrent.futures import ThreadPoolExecutor

from swgoh_comlink import SwgohComlink

with SwgohComlink() as comlink, ThreadPoolExecutor(max_workers=8) as pool:
    players = list(pool.map(lambda code: comlink.get_player(allycode=code), allycodes))
```

The client's own state is guarded by locks:

- The game data version cache and the `get_enums()` cache each have a
  `threading.Lock`. Threads that find the cache empty at the same time wait
  for one request rather than each sending their own.
- The [retry pacer](api/comlink.md#retries-and-pacing) reserves each call's
  slot under a `threading.Lock`, so pacing and the hold after a rate refusal
  apply across all threads using the client.

Share one client rather than creating one per thread, so the threads share
its connection pool and its pacing.

## SwgohComlinkAsync

A `SwgohComlinkAsync` belongs to one event loop. Its caches are guarded by
`asyncio.Lock`, and its HTTP connections are tied to the loop that opened
them, so do not use one instance from another loop or another thread. Many
tasks on the same loop can share it; see
[Retries and Pacing](api/async.md#retries-and-pacing). If you run several
event loops, create a client in each.

## get_enums()

`get_enums()` caches its response on the client as `enums` and returns that
same dict to every caller until the game data version changes. Treat it as
read-only. If you need to change it, copy it first:

```python
import copy

enums = copy.deepcopy(comlink.get_enums())
```

The client also keeps the game data version the enums were fetched under, as
`enums_version`. Reading `comlink.enums` and then `comlink.enums_version` is two
reads, so a refresh in another thread between them can give you the new enums
with the old version. When the two must match, read them together from
`enums_cache`, which `get_enums()` replaces in a single step:

```python
cached = comlink.enums_cache  # a CachedEnums record
if cached.enums is not None:
    print(cached.version, len(cached.enums))
```

## StatCalc and StatCalcAsync

One calculator can be shared between threads, and its `calc_*` methods can run
in parallel: they read the game data tables but do not change them. The same
holds for the `acalc_*` methods of `StatCalcAsync`, which run `calc_*` on the
calculator's own worker threads (see below).

The `calc_*` methods write their results (`stats` and `gp`) into the unit,
crew or player dicts you pass in. Two threads must not calculate the same unit
or player dict at the same time, and nothing else should read or change a dict
while its calculation runs. Give each thread its own units and players.

For replacing a calculator's game data while it is in use, see the
[StatCalc API](api/statcalc.md#async-usage-statcalcasync).

### How `acalc_*` runs

The `acalc_*` methods do not use `asyncio.to_thread` or the event loop's default
executor. Each `StatCalcAsync` owns a thread pool, started on the first call, whose
threads are named `swgoh-statcalc_<n>`:

- **With the GIL, calls are queued.** The default is one worker thread. Concurrent
  `acalc_*` calls on one calculator, from any task or thread, run one at a time in the order
  they arrived. `asyncio.gather` over them is no faster than awaiting them in turn, but the
  event loop waits for the GIL far less than it would with many threads computing at once.
- **On a free-threaded build, calls run in parallel.** The default is one worker per CPU, at
  most 8. The calculation only reads the game data tables, so parallel calls are safe; the
  rule about not sharing a unit or player dict still applies.
- Pass `max_workers` to `StatCalcAsync(...)` or `create()` to choose the count.
- A calculator is not tied to an event loop. Its worker threads belong to the calculator,
  so the calls of every loop that uses it share one queue.
- **Fork.** A child process forked from a program that used the calculator starts its own
  worker threads on its first call: the parent's threads do not exist in the child.
- **Copies and pickles.** `copy.copy`, `copy.deepcopy` and `pickle` leave the thread pool
  out. A copy, or an unpickled calculator, starts its own on first use.
- **Shutdown.** `await calc.aclose()` (or `async with`) stops the threads after the calls
  already queued have finished. It is optional: the threads also stop when the calculator
  is garbage collected, and idle threads never keep the interpreter from exiting. A calculation that is running
  finishes first, so it delays exit until it is done.
