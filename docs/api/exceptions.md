# Exceptions

All custom exceptions raised by `swgoh_comlink` inherit from
`SwgohComlinkException`. Catching this base class is sufficient to handle any
error from the library. Every class is importable from `swgoh_comlink` as well as
from `swgoh_comlink.exceptions`. For what to do about each one, see the
[Errors guide](../errors.md).

```python
from swgoh_comlink import SwgohComlink
from swgoh_comlink.exceptions import SwgohComlinkException, SwgohComlinkValueError, SwgohComlinkTypeError

comlink = SwgohComlink()

try:
    player = comlink.get_player(allycode=123)
except SwgohComlinkValueError:
    print("Invalid allycode format")
except SwgohComlinkTypeError:
    print("Invalid argument type")
except SwgohComlinkException:
    print("Comlink request failed")
```

## Response decoding errors

When comlink answers with a success status but the body is not UTF-8 JSON, or
is a JSON scalar (`null`, a number, a string) instead of an object or array,
the clients raise `SwgohComlinkDecodeError`. The underlying
`json.JSONDecodeError` or `UnicodeDecodeError` is kept as `__cause__`, and the
response body is not included in the message. `SwgohComlinkDecodeError` is
also a `ValueError`, so handlers written against the earlier
`json.JSONDecodeError` keep working.

A call that passes `decode_as` raises the same exception when the response does
not match the type. The message names the type and the place in the response;
`__cause__` is then msgspec's `ValidationError` or `DecodeError`. See
[Typed Responses](../typed-responses.md#errors).

## HTTP errors

When comlink answers with an HTTP error status, the clients raise a
`SwgohComlinkHTTPError` (or one of its subclasses) from the original
`httpx2.HTTPStatusError`. `str(exc)` is `"HTTP {status}: {body}"`, as it has
always been, so existing handlers that catch `SwgohComlinkException` keep
working. Since v2.9 a body longer than 512 characters is cut in the message and
followed by `… (N bytes total)`; classification, `code` and `detail` still use
the full body, which stays available as `exc.response.text`.

| Exception | Raised for |
|---|---|
| `SwgohComlinkRateLimitError` | HTTP 429, or the game's `Rate exceeded!` refusal (sent as HTTP 502) |
| `SwgohComlinkUnavailableError` | HTTP 503, comlink busy or not ready |
| `SwgohComlinkClientError` | Any other 4xx, the request was rejected |
| `SwgohComlinkHTTPError` | Any other error status (5xx) |

Each one has these attributes:

- `status`: the HTTP status code.
- `code` and `detail`: the `code` and `message` fields of comlink's JSON error
  body (`detail` is the raw body text when the body is not JSON).
- `retry_after`: the `Retry-After` header in seconds, or `None`.
- `response`: the `httpx2.Response`. It is an `httpx.Response` only on the deprecated legacy
  `httpx` package, so an `isinstance` check against one package's `Response` fails for
  the other's (see the [migration guide](../migration.md#if-you-use-the-http-objects-directly)).

Game error codes look like `GAME_<n>`, and the number can differ between calls
that fail for the same reason. Match on the exception class, not on `code`.

```python
from swgoh_comlink import SwgohComlink
from swgoh_comlink.exceptions import (
    SwgohComlinkClientError,
    SwgohComlinkHTTPError,
    SwgohComlinkRateLimitError,
)

comlink = SwgohComlink()

try:
    player = comlink.get_player(allycode=123456789)
except SwgohComlinkRateLimitError as exc:
    print(f"Rate limited, retry in {exc.retry_after or 5} s")
except SwgohComlinkClientError as exc:
    print(f"Rejected ({exc.status} {exc.code}): {exc.detail}")
except SwgohComlinkHTTPError as exc:
    print(f"Comlink error {exc.status}")
```

To have the client retry rate refusals and 503 responses for you, pass a
[`RetryPolicy`](../retries.md).

## Transport errors

A network failure raises `SwgohComlinkTransportError`, or one of its subclasses when the
kind of failure is known. All of them are `SwgohComlinkException`s, so a handler written
for the earlier bare `SwgohComlinkException` keeps working.

| Exception | Raised for | Request sent? |
|---|---|---|
| `SwgohComlinkConnectionError` | No connection could be made: refused, host name not found, connect timeout, no free pooled connection | No |
| `SwgohComlinkTimeoutError` | A timeout of any kind ran out | Maybe |
| `SwgohComlinkConnectTimeoutError` | Connecting, or waiting for a pooled connection, timed out. Both of the above | No |
| `SwgohComlinkTransportError` | Any other network failure: the connection broke, the server broke the HTTP protocol, too many redirects | Maybe |

Each one has `method`, `endpoint` and `url` (the base URL, without credentials), and
the HTTP library's own exception as `__cause__`. `str(exc)` reads like
`POST /player to http://localhost:3000 failed: connection refused (...)`. Before v2.10
`exc.args[0]` was the HTTP library's exception; it is now this message. A request that
was never sent is safe to repeat, and `RetryPolicy(retry_connect_errors=True)` does it
for you. See [Errors](../errors.md#was-the-request-sent).

## API Reference

### SwgohComlinkException

::: swgoh_comlink.exceptions.SwgohComlinkException
    options:
      show_root_heading: false
      show_root_toc_entry: false
      heading_level: 4
      show_if_no_docstring: false

### SwgohComlinkValueError

::: swgoh_comlink.exceptions.SwgohComlinkValueError
    options:
      show_root_heading: false
      show_root_toc_entry: false
      heading_level: 4
      show_if_no_docstring: false

### SwgohComlinkTypeError

::: swgoh_comlink.exceptions.SwgohComlinkTypeError
    options:
      show_root_heading: false
      show_root_toc_entry: false
      heading_level: 4
      show_if_no_docstring: false

### SwgohComlinkHTTPError

::: swgoh_comlink.exceptions.SwgohComlinkHTTPError
    options:
      show_root_heading: false
      show_root_toc_entry: false
      heading_level: 4
      show_if_no_docstring: false

### SwgohComlinkRateLimitError

::: swgoh_comlink.exceptions.SwgohComlinkRateLimitError
    options:
      show_root_heading: false
      show_root_toc_entry: false
      heading_level: 4
      show_if_no_docstring: false

### SwgohComlinkUnavailableError

::: swgoh_comlink.exceptions.SwgohComlinkUnavailableError
    options:
      show_root_heading: false
      show_root_toc_entry: false
      heading_level: 4
      show_if_no_docstring: false

### SwgohComlinkClientError

::: swgoh_comlink.exceptions.SwgohComlinkClientError
    options:
      show_root_heading: false
      show_root_toc_entry: false
      heading_level: 4
      show_if_no_docstring: false

### SwgohComlinkDecodeError

::: swgoh_comlink.exceptions.SwgohComlinkDecodeError
    options:
      show_root_heading: false
      show_root_toc_entry: false
      heading_level: 4
      show_if_no_docstring: false

### SwgohComlinkTransportError

::: swgoh_comlink.exceptions.SwgohComlinkTransportError
    options:
      show_root_heading: false
      show_root_toc_entry: false
      heading_level: 4
      show_if_no_docstring: false

### SwgohComlinkConnectionError

::: swgoh_comlink.exceptions.SwgohComlinkConnectionError
    options:
      show_root_heading: false
      show_root_toc_entry: false
      heading_level: 4
      show_if_no_docstring: false

### SwgohComlinkTimeoutError

::: swgoh_comlink.exceptions.SwgohComlinkTimeoutError
    options:
      show_root_heading: false
      show_root_toc_entry: false
      heading_level: 4
      show_if_no_docstring: false

### SwgohComlinkConnectTimeoutError

::: swgoh_comlink.exceptions.SwgohComlinkConnectTimeoutError
    options:
      show_root_heading: false
      show_root_toc_entry: false
      heading_level: 4
      show_if_no_docstring: false

### SwgohComlinkDeprecationWarning

::: swgoh_comlink.exceptions.SwgohComlinkDeprecationWarning
    options:
      show_root_heading: false
      show_root_toc_entry: false
      heading_level: 4
      show_if_no_docstring: false
