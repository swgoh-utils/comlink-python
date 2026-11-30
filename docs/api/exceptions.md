# Exceptions

All custom exceptions raised by `swgoh_comlink` inherit from
`SwgohComlinkException`. Catching this base class is sufficient to handle any
error from the library.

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
[`RetryPolicy`](comlink.md#retries-and-pacing).

## API Reference

### SwgohComlinkException

::: swgoh_comlink.exceptions.SwgohComlinkException
    options:
      show_root_heading: true
      show_root_full_path: false
      show_if_no_docstring: false

### SwgohComlinkValueError

::: swgoh_comlink.exceptions.SwgohComlinkValueError
    options:
      show_root_heading: true
      show_root_full_path: false
      show_if_no_docstring: false

### SwgohComlinkTypeError

::: swgoh_comlink.exceptions.SwgohComlinkTypeError
    options:
      show_root_heading: true
      show_root_full_path: false
      show_if_no_docstring: false

### SwgohComlinkHTTPError

::: swgoh_comlink.exceptions.SwgohComlinkHTTPError
    options:
      show_root_heading: true
      show_root_full_path: false
      show_if_no_docstring: false

### SwgohComlinkRateLimitError

::: swgoh_comlink.exceptions.SwgohComlinkRateLimitError
    options:
      show_root_heading: true
      show_root_full_path: false
      show_if_no_docstring: false

### SwgohComlinkUnavailableError

::: swgoh_comlink.exceptions.SwgohComlinkUnavailableError
    options:
      show_root_heading: true
      show_root_full_path: false
      show_if_no_docstring: false

### SwgohComlinkClientError

::: swgoh_comlink.exceptions.SwgohComlinkClientError
    options:
      show_root_heading: true
      show_root_full_path: false
      show_if_no_docstring: false
