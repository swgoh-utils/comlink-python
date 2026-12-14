# Configuration

`SwgohComlink` and `SwgohComlinkAsync` take the same constructor arguments. Every argument
has a default, so `SwgohComlink()` connects to a Comlink service on `localhost:3000`
without HMAC signing, unless `COMLINK_ACCESS_KEY` and `COMLINK_SECRET_KEY` are both set. The first nine arguments can be passed by position; the rest are
keyword-only.

```python
from swgoh_comlink import SwgohComlink

comlink = SwgohComlink("https://comlink.example.com", access_key="...", secret_key="...")
```

## Arguments

### Connection

| Argument | Type | Default | What it does |
|----------|------|---------|--------------|
| `url` | `str` | `"http://localhost:3000"` | Base URL of the Comlink service. Must be an `http` or `https` URL with a host. |
| `stats_url` | `str` | `"http://localhost:3223"` | Base URL of the swgoh-stats service that `get_unit_stats()` calls. |
| `host` | `str | None` | `None` | Host name or IP address. When given, `url` and `stats_url` are ignored. |
| `port` | `int | None` | `None` | Comlink port. With `host` it defaults to `3000`; without `host` it replaces the port in `url`. |
| `stats_port` | `int | None` | `None` | swgoh-stats port. With `host` it defaults to `3223`; without `host` it replaces the port in `stats_url`. |
| `verify_ssl` | `bool` | `True` | Check TLS certificates of `https` URLs. Applies to both services. |

### Authentication

| Argument | Type | Default | What it does |
|----------|------|---------|--------------|
| `access_key` | `str | None` | `None` | HMAC public key. Read from `COMLINK_ACCESS_KEY` when not passed. |
| `secret_key` | `str | None` | `None` | HMAC private key. Read from `COMLINK_SECRET_KEY` when not passed. |

### Timeouts

| Argument | Type | Default | What it does |
|----------|------|---------|--------------|
| `timeout` | `float | Timeout | None` | `None` (120 s) | Timeout for every endpoint except `/data`, including the stats service. |
| `game_data_timeout` | `float | Timeout | None` | `None` (300 s) | Timeout for `/data` (`get_game_data()`). |

### Response limits

| Argument | Type | Default | What it does |
|----------|------|---------|--------------|
| `max_response_bytes` | `int | None` | `None` | Largest decoded response body accepted from any endpoint except `/data`. |
| `max_game_data_bytes` | `int | None` | `None` | The same limit for `/data`. |

### Retry

| Argument | Type | Default | What it does |
|----------|------|---------|--------------|
| `retry` | `RetryPolicy | None` | `None` | Retries rate refusals and HTTP 503, and optionally spaces calls to one endpoint. `None` makes one attempt per call and never waits. |

### Connection pool

| Argument | Type | Default | What it does |
|----------|------|---------|--------------|
| `limits` | `httpx2.Limits | None` | `None` | Pool limits for both HTTP clients. `None` keeps the `httpx2` defaults: 100 connections, 20 kept alive, idle ones closed after 5 s. |

### Caching

| Argument | Type | Default | What it does |
|----------|------|---------|--------------|
| `version_cache_ttl` | `float` | `3600` | Seconds to cache the game and localization versions from `/metadata`. `0` turns the cache off, `math.inf` keeps it for the life of the client. See [Fetching Game Data](game-data.md#the-version-cache). |

`retry`, `limits`, `timeout`, `game_data_timeout`, `max_response_bytes` and
`max_game_data_bytes` raise `SwgohComlinkTypeError` for a value of the wrong type, and
`SwgohComlinkValueError` for one out of range, when the client is built. So does a
negative `version_cache_ttl`, with `SwgohComlinkValueError`. The other arguments are not
type-checked: a `version_cache_ttl` that is not a number raises a bare `TypeError`, and a
`verify_ssl` that is not a bool is handed to the HTTP library. `retry` must be a
[`RetryPolicy`](retries.md).

## Environment variables

| Variable | Read when | Notes |
|----------|-----------|-------|
| `COMLINK_ACCESS_KEY`, `COMLINK_SECRET_KEY` | A client is built without the matching argument | HMAC signing turns on only when both keys are set. If only one is, the client logs a warning and does not sign. |
| `ACCESS_KEY`, `SECRET_KEY` | A client is built, neither `COMLINK_*` variable is set, and the matching argument is missing | Deprecated. Emits a `SwgohComlinkDeprecationWarning`. See [Deprecations](deprecations.md). |
| `SWGOH_COMLINK_HTTP_BACKEND` | The first time `swgoh_comlink` is imported | `httpx2` (the default) or the deprecated `httpx`. Any other value raises `ImportError`. See [Staying on httpx for now](migration.md#staying-on-httpx-for-now). |

An argument beats the environment, key by key. The generic `ACCESS_KEY` and `SECRET_KEY`
names are used only when neither `COMLINK_*` name is set, so a key pair is never built
from both. The library does not read `.env` files; load them in your application.

## Where the client connects

`url`, `host`, `port`, `stats_url` and `stats_port` combine like this:

| You pass | Comlink URL | swgoh-stats URL |
|----------|-------------|-----------------|
| nothing | `http://localhost:3000` | `http://localhost:3223` |
| `url="https://comlink.example.com"` | `https://comlink.example.com:443` | `http://localhost:3223` |
| `url="http://localhost:3000", port=3500` | `http://localhost:3500` | `http://localhost:3223` |
| `host="comlink.example.com"` | `http://comlink.example.com:3000` | `http://comlink.example.com:3223` |
| `host="comlink.example.com", port=3500, stats_port=3600` | `http://comlink.example.com:3500` | `http://comlink.example.com:3600` |
| `host="comlink.example.com", url="http://other:3000"` | `http://comlink.example.com:3000` | `http://comlink.example.com:3223` |

- `host` always builds `http` URLs. To use `https`, pass a `url` (and a `stats_url`) instead.
- A trailing slash is removed. An `https` URL without a port gets `:443`.
- `host` also sets the stats URL. If the stats service runs elsewhere, use `url` and
  `stats_url` instead of `host`.

### URL rules

`url` is checked when the client is built, so a mistake fails at once instead of on the
first request. It must be an `http` or `https` URL that names a host; otherwise the client
raises `SwgohComlinkValueError`. A missing scheme is the usual cause, and the message
suggests the fix:

```python
from swgoh_comlink import SwgohComlink, SwgohComlinkValueError

try:
    SwgohComlink(url="comlink.example.com:3000")
except SwgohComlinkValueError as exc:
    print(exc)
# url must be an http or https URL with a host, such as 'http://localhost:3000'; got
# 'comlink.example.com:3000'. If the scheme is missing, pass 'http://comlink.example.com:3000'.
```

A `stats_url` without a scheme or host is not rejected when the client is built, because
many programs never call `get_unit_stats()`. A call to the stats service then fails. One that
cannot be parsed at all, such as an invalid port, raises `SwgohComlinkValueError` at
construction, as does an unparseable `url`, `port` or `stats_port`. `url` is not checked for a
scheme or host when `host` is given, since `host` replaces it.

Credentials written into a URL (`http://user:password@host`) are accepted and sent, also when
the client fills in or replaces the port. They are left out of the error messages, of the
client's `repr()` and of the warning below.

### IPv6

Pass an IPv6 address as `host`, with or without brackets, or write it with brackets in a
URL. The client adds the brackets where a URL needs them:

```python
from swgoh_comlink import SwgohComlink

SwgohComlink(host="::1")             # http://[::1]:3000
SwgohComlink(host="::1", port=3500)  # http://[::1]:3500
SwgohComlink(url="http://[::1]:3000")
```

### Plain HTTP and HMAC

HMAC signing proves who sent a request. Over plain `http` it does not stop someone on the
network path from changing responses or replaying signed requests. When signing is on and
the Comlink or stats URL is `http://` to a host other than `localhost`, `127.0.0.0/8` or
`::1`, the client logs one warning and carries on. Use `https` or a private network.

## Timeouts

A timeout stops a call that waits too long. Both arguments take a number of seconds, an
`httpx2.Timeout`, or `None` for the default (120 s for `timeout`, 300 s for
`game_data_timeout`). A number must be finite and greater than zero.

A single number is not a deadline for the whole call. It applies to each phase on its own:
connecting, waiting for a free pooled connection, sending the request, and every read of
the response. A host that does not answer takes up to that long to fail, and a response
that keeps trickling in can take longer than the number in total.

To give the phases different limits, pass an `httpx2.Timeout`. A short connect timeout
fails fast when the service is down, while the read timeout stays long enough for a large
response:

```python
import httpx2

from swgoh_comlink import SwgohComlink

comlink = SwgohComlink(
    timeout=httpx2.Timeout(120, connect=5),
    game_data_timeout=httpx2.Timeout(300, connect=5),
)
```

A `Timeout` is used as given. `httpx2.Timeout(None)` turns timeouts off. On the deprecated
legacy backend, pass that package's `Timeout` instead. A timeout raises
[`SwgohComlinkTimeoutError`](errors.md#was-the-request-sent), and a connect timeout raises
`SwgohComlinkConnectTimeoutError`. Only the connect case is safe to retry; see
[Retries and Rate Limits](retries.md).

## Response limits

By default the client reads each response in full. `max_response_bytes` and
`max_game_data_bytes` make it raise `SwgohComlinkValueError` for a larger body. See
[Limiting Response Size](api/comlink.md#limiting-response-size) for how the limits count
and when they raise, and [Fetching Game Data](game-data.md#response-size-limits) for sizes.

## Connection pool

Both HTTP clients, one for Comlink and one for swgoh-stats, are built with the same
`limits`. An `httpx2.Limits` object does not fall back to the client defaults for fields
you leave out: a field left at `None` means no limit. To change only the idle timeout and
keep the default caps, write all three:

```python
import httpx2

from swgoh_comlink import SwgohComlink

comlink = SwgohComlink(
    limits=httpx2.Limits(max_connections=100, max_keepalive_connections=20, keepalive_expiry=30)
)
```

An `httpx.Limits` still works until v3, with a deprecation warning; see the
[migration guide](migration.md#if-you-pass-limits).

## Closing the client

The clients keep connections open between calls. Use a context manager, or call `close()`
(`aclose()` on the async client) when you are done. Closing also closes the stats client,
even if closing the first one fails.

```python
from swgoh_comlink import SwgohComlink

with SwgohComlink() as comlink:
    comlink.get_player(allycode=245866537)
```

## Checking the service

`get_livez()` and `get_readyz()` ask the service whether it is alive and ready, in a single
attempt that is never retried or paced. See
[Retries and Rate Limits](retries.md#health-probes).
