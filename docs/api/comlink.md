# SwgohComlink API

`SwgohComlink` is the synchronous client for a running `swgoh-comlink` service.
Each method sends one request and returns the decoded JSON response. For
`async`/`await` code, use [`SwgohComlinkAsync`](async.md), which has the same
methods and constructor arguments.

## Quick Start

```python
from swgoh_comlink import SwgohComlink

with SwgohComlink() as comlink:
    player = comlink.get_player(allycode=245866537)
    guild = comlink.get_guild(guild_id=player["guildId"])
```

Without a context manager, call `close()` when done:

```python
comlink = SwgohComlink()
try:
    player = comlink.get_player(allycode=245866537)
finally:
    comlink.close()
```

## Connecting to Comlink

The client connects to `http://localhost:3000` by default. Point it at another
service with either a full `url`, or a `host` and `port`:

```python
comlink = SwgohComlink(url="http://comlink.example.com:3000")
comlink = SwgohComlink(host="comlink.example.com", port=3000)
```

When `host` is given, `url` and `stats_url` are ignored.

If your comlink service requires HMAC signing, pass `access_key` and
`secret_key`. When they are not passed, the client reads them from the
`COMLINK_ACCESS_KEY` and `COMLINK_SECRET_KEY` environment variables. Signing is
turned on only when both keys are set; if only one is set, the client logs a
warning. The old `ACCESS_KEY` and `SECRET_KEY` names still work but are
deprecated, and are read only when neither `COMLINK_*` name is set.

`url` must be an `http` or `https` URL with a host; the client raises
`SwgohComlinkValueError` when it is built otherwise. The
[Configuration guide](../configuration.md) lists every constructor argument, the environment
variables, and how `url`, `host` and the ports combine. The
[API Reference](#swgoh_comlink.swgoh_comlink.SwgohComlink) below has the signatures.

## Handling Errors

When comlink answers with an HTTP error status, the client raises a
[typed HTTP error](exceptions.md#http-errors), such as
`SwgohComlinkRateLimitError` for a rate refusal or `SwgohComlinkClientError`
for a rejected request. A network failure raises a
[transport error](exceptions.md#transport-errors):
`SwgohComlinkConnectionError` when no connection could be made, or
`SwgohComlinkTimeoutError` when a timeout ran out. All of them subclass
`SwgohComlinkException`. The [Errors guide](../errors.md) says which to catch and when it
is safe to repeat a call.

## Timeouts

Requests time out after 120 seconds, and `get_game_data()` after 300. The keyword-only
`timeout` and `game_data_timeout` arguments change them. A number applies to each phase of
the request on its own; an `httpx2.Timeout` sets the phases apart, for example a short
connect timeout. See [Timeouts](../configuration.md#timeouts).

## Health Checks

`get_livez()` asks whether the Comlink service is alive, and `get_readyz()` whether it is
ready to answer game requests. Each returns the decoded JSON body, `{"status": "ok"}` when
healthy. They make a single attempt: they are never retried or paced, whatever the client's
`retry` policy, so a service that is still starting raises
`SwgohComlinkUnavailableError` at once.

```python
from swgoh_comlink import SwgohComlink, SwgohComlinkException

with SwgohComlink() as comlink:
    try:
        comlink.get_readyz()
    except SwgohComlinkException as exc:
        print(f"Comlink is not ready: {exc}")
```

## Limiting Response Size

By default the client reads each response in full, however large it is. On a
host with little memory, such as a Raspberry Pi, two keyword-only arguments
cap how much of a response body the client will read:

- `max_response_bytes`: every endpoint except `/data`, including the stats
  service used by `get_unit_stats`.
- `max_game_data_bytes`: `/data` only (`get_game_data`). It is separate
  because game data is far larger than any other response, for the same reason
  `/data` has its own, longer timeout.

Both default to `None`, which means no limit. Limits count decoded bytes,
after any gzip decompression. When a limit is set:

- A success response whose `Content-Length` is over the limit raises
  `SwgohComlinkValueError` before any of the body is read. `Content-Length` is
  the compressed size, so this check catches only bodies that are too large
  even before decompression.
- Otherwise the client counts bytes as they arrive and raises
  `SwgohComlinkValueError` as soon as the count passes the limit. This also
  stops a small compressed body that would expand to a very large one. The
  count is checked after each decoded chunk, so memory use can pass the limit
  by up to one chunk.
- An HTTP error response is read up to the limit, and the body is cut there.
  The [typed HTTP error](exceptions.md#http-errors) is raised as usual, so
  `retry` still applies.

`SwgohComlinkValueError` from a limit is never retried. Raise the limit, or set
it to `None`, for calls that need more.

Measured decoded sizes in November 2026 (they grow with game updates, so leave
headroom):

| Call | Size |
|------|------|
| `get_game_metadata()` | 43 KB |
| `get_player()` | 1.5 MB |
| `get_localization()` | 46 MB |
| `get_localization(unzip=True)` | 228 MB |
| `get_game_data(request_segment=1)` | 111 MB |
| `get_game_data()`, all collections | 405 MB |

The 405 MB figure is a full fetch with the default `include_pve_units=True`, from an earlier
measurement. [Fetching Game Data](../game-data.md#what-a-full-fetch-costs) gives
348 MB for a fetch with `include_pve_units=False` on game data 0.41.1. Sizes vary with both.

```python
from swgoh_comlink import SwgohComlink

MiB = 1024 * 1024
comlink = SwgohComlink(max_response_bytes=64 * MiB, max_game_data_bytes=512 * MiB)
```

With these values `get_localization(unzip=True)` fails; use `unzip=False` or a
larger `max_response_bytes` for it.

## Retries and Pacing

By default a client makes exactly one attempt per call and raises the
[typed error](exceptions.md) on failure. Pass a `RetryPolicy`
as the keyword-only `retry` argument to retry the failures that mean the call
was not carried out:

- rate refusals (`SwgohComlinkRateLimitError`: HTTP 429, or the game's
  `Rate exceeded!`)
- HTTP 503 (`SwgohComlinkUnavailableError`)
- failures to connect (`SwgohComlinkConnectionError`), only with
  `retry_connect_errors=True`

Other errors are raised at once, and a request that was sent and then timed out or
broke is never retried. Before each retry the client waits for `Retry-After` or the next
`backoff` value (5, 10, 20 and 40 seconds by default), plus jitter. A rate refusal also
holds back its endpoint for all callers on the client. `min_interval` spaces calls to the
same endpoint, so 0.4 seconds keeps a burst well under the game's limit of roughly 15 calls
a second to one endpoint. The [Retries and Rate Limits guide](../retries.md) explains each of these,
and gives a policy to start from.

```python
from swgoh_comlink import RetryPolicy, SwgohComlink

comlink = SwgohComlink(retry=RetryPolicy(attempts=3, min_interval=0.4))
player = comlink.get_player(allycode=245866537)
```

`SwgohComlinkAsync` accepts the same argument; see
[its retries section](async.md#retries-and-pacing) for how waits behave with
concurrent tasks.

::: swgoh_comlink.retry.RetryPolicy
    options:
      show_root_heading: true
      show_root_full_path: false
      show_if_no_docstring: false

## Stat Calculation

To add stats and Galactic Power to the units in a player profile, pass the
roster to `StatCalc`, which runs the calculation locally:

```python
from swgoh_comlink import StatCalc, SwgohComlink

with SwgohComlink() as comlink:
    calc = StatCalc()
    player = comlink.get_player(allycode=245866537)
    calc.calc_roster_stats(player["rosterUnit"])
```

See the [StatCalc API](statcalc.md) for full details.

## Sharing Between Threads

One `SwgohComlink` can be shared between threads. See
[Threads and Event Loops](../thread-safety.md) for what is safe to share.

`comlink.enums_cache` returns the cached `get_enums()` response and its game
data version as one record, so the two always belong to the same fetch:

::: swgoh_comlink._base.CachedEnums
    options:
      show_root_heading: true
      show_root_full_path: false
      show_if_no_docstring: false

## API Reference

::: swgoh_comlink.swgoh_comlink.SwgohComlink
    options:
      show_root_heading: true
      show_root_full_path: false
      show_if_no_docstring: false
