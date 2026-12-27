# Errors

Every exception the clients raise on purpose is a `SwgohComlinkException`, and every class
is importable from the top-level package:

```python
from swgoh_comlink import SwgohComlinkException, SwgohComlinkRateLimitError
```

This page explains what each one means and what to do about it. The classes themselves are
listed in the [Exceptions API](api/exceptions.md).

## The exception tree

```text
SwgohComlinkException
├── SwgohComlinkValueError            (also a ValueError)
├── SwgohComlinkTypeError             (also a TypeError)
├── SwgohComlinkDecodeError           (also a ValueError)
├── SwgohComlinkHTTPError
│   ├── SwgohComlinkRateLimitError
│   ├── SwgohComlinkUnavailableError
│   └── SwgohComlinkClientError
└── SwgohComlinkTransportError
    ├── SwgohComlinkConnectionError
    │   └── SwgohComlinkConnectTimeoutError   (also a SwgohComlinkTimeoutError)
    └── SwgohComlinkTimeoutError
```

`SwgohComlinkDeprecationWarning` is not an exception: it is a `FutureWarning` that marks
spellings removed in v3. See [Deprecations](deprecations.md).

| Exception | Raised when | Request sent? | What to do |
|-----------|-------------|---------------|------------|
| `SwgohComlinkValueError` | An argument has an invalid value, such as a bad allycode, an unknown league or a `url` without a host, or two arguments that cannot be combined. Also raised when a response is over `max_response_bytes` or `max_game_data_bytes`. | No, except for a size limit | Fix the call. For a size limit, raise the limit. |
| `SwgohComlinkTypeError` | An argument has the wrong type, including a `decode_as` that is not a type msgspec can decode into, and a `decode_as` model passed to `StatCalc` or a helper function, which read dictionaries. | No | Fix the call. |
| `SwgohComlinkRateLimitError` | HTTP 429, or the game's `Rate exceeded!` refusal (sent as HTTP 502). | Yes, not carried out | Wait and repeat. A `RetryPolicy` does it for you. |
| `SwgohComlinkUnavailableError` | HTTP 503: Comlink is busy or not ready. | Yes, not carried out | Wait and repeat. A `RetryPolicy` does it for you. |
| `SwgohComlinkClientError` | Any other 4xx: Comlink rejected the request. | Yes, rejected | Do not repeat it unchanged. Read `detail`. |
| `SwgohComlinkHTTPError` | Any other error status, such as a plain 500 or 502. | Yes, outcome unknown | Treat as a failure of the service. Repeat only if that is safe for you. |
| `SwgohComlinkConnectionError` | No connection could be made: refused, host name not found, connect timeout, no free pooled connection. | No | Safe to repeat. `RetryPolicy(retry_connect_errors=True)` does it for you. |
| `SwgohComlinkTimeoutError` | A timeout ran out after the request was sent: sending it or waiting for the response. | Maybe | Comlink may have acted on it. Repeat only if that is safe. |
| `SwgohComlinkConnectTimeoutError` | Connecting, or waiting for a pooled connection, timed out. | No | Same as `SwgohComlinkConnectionError`. |
| `SwgohComlinkTransportError` | Any other network failure: the connection broke in transit, the server broke the HTTP protocol, too many redirects. | Maybe | Same as `SwgohComlinkTimeoutError`. |
| `SwgohComlinkDecodeError` | A success response whose body is not UTF-8 JSON, or is a JSON scalar. With `decode_as`, a response that does not match the type. | Yes, carried out | Report it; the service answered with something unexpected. With `decode_as`, check the type against the message: see [Typed Responses](typed-responses.md#errors). |
| `SwgohComlinkException` | Raised on its own in rare cases, such as a `/metadata` response that lacks the version a call needs. | Yes | Report it. |

## What `except SwgohComlinkException` catches

All of the above: argument errors, HTTP errors, network errors and decode errors from the
clients. The library's subclasses stay catchable by the built-in class they mix in:
`SwgohComlinkValueError` and `SwgohComlinkDecodeError` by `ValueError`,
`SwgohComlinkTypeError` by `TypeError`.

Both `SwgohComlinkDecodeError` and `SwgohComlinkValueError` are `ValueError`s, but neither is
a subclass of the other, so `except SwgohComlinkValueError` does not catch a decode error.

`except SwgohComlinkException` does not catch:

- A `SwgohComlinkDeprecationWarning` that a warning filter has turned into an error: it is a
  `FutureWarning`, not a `SwgohComlinkException`.
- Built-in exceptions from `StatCalc` (`KeyError`, `ValueError`, `TypeError`, `RuntimeError`). See
  [Errors](api/statcalc.md#errors) in the StatCalc API.
- `asyncio.CancelledError` and `KeyboardInterrupt`.
- An `ImportError` at import time for a bad `SWGOH_COMLINK_HTTP_BACKEND`.
- An `ImportError` from a call that passes `decode_as` when the optional `msgspec` package is not
  installed. It is raised before any request is sent. See [Typed Responses](typed-responses.md#installing).

A network failure never reaches your code as an `httpx2` exception. If you catch
`SwgohComlinkException` where you used to catch `requests.RequestException`, you still see
every network error.

## Was the request sent?

The classes split into three groups, which decide whether repeating a call is safe:

- **Never sent.** `SwgohComlinkConnectionError` (and `SwgohComlinkConnectTimeoutError`),
  and the argument errors `SwgohComlinkValueError` and `SwgohComlinkTypeError` (except for a
  response size limit, which is raised after Comlink answered). Repeating is safe, and for
  an argument error pointless until you change the call.
- **Sent and not carried out.** `SwgohComlinkRateLimitError` and
  `SwgohComlinkUnavailableError`. Comlink said no before doing anything, so repeating is
  safe after a pause.
- **Sent, and it may have happened.** `SwgohComlinkTimeoutError`,
  `SwgohComlinkTransportError` and a plain `SwgohComlinkHTTPError`. The client never
  retries these on its own. For a call that only fetches data, repeating it yourself does
  no harm.

A connect timeout is both a connection error and a timeout error. When you catch
both, put `SwgohComlinkConnectionError` first so a connect timeout is treated as "never
sent".

## Attributes

HTTP errors (`SwgohComlinkHTTPError` and its subclasses):

| Attribute | Value |
|-----------|-------|
| `status` | The HTTP status code. |
| `code` | The `code` of Comlink's JSON error body, or `None`. Game codes look like `GAME_<n>` and the number varies between calls, so match on the class instead. |
| `detail` | The `message` of the JSON error body, or the raw body text when it is not JSON. |
| `retry_after` | The `Retry-After` header in seconds, or `None`. |
| `response` | The `httpx2.Response`. |

`str(exc)` is `HTTP <status>: <body>`, with a body over 512 characters cut. The full body
stays in `exc.response.text`.

Transport errors (`SwgohComlinkTransportError` and its subclasses):

| Attribute | Value |
|-----------|-------|
| `method` | The HTTP method, such as `"POST"`. |
| `endpoint` | The endpoint without its leading slash, such as `"player"`. A stats call includes its query string. |
| `url` | The base URL the request went to, without any user name or password. |
| `__cause__` | The HTTP library's own exception, such as `httpx2.ConnectError`. |

`str(exc)` names the call, the service and the kind of failure, then the HTTP library's
message in parentheses:

```text
POST /player to http://localhost:3000 failed: connection refused ([Errno 61] Connection refused)
```

It never contains headers, the request body or credentials. Before 2.10 `exc.args[0]` of a
network failure was the HTTP library's exception; it is now this message, and the HTTP
library's exception is `exc.__cause__`.

## Handling each case

This function treats the four common failures differently. The rate limit gets a pause and
one more try, unavailability and a refused connection mean "try later", a timeout is logged
with the call that timed out, and a rejected request is not repeated.

```python
import logging
import time

from swgoh_comlink import (
    SwgohComlink,
    SwgohComlinkClientError,
    SwgohComlinkConnectionError,
    SwgohComlinkException,
    SwgohComlinkRateLimitError,
    SwgohComlinkTimeoutError,
    SwgohComlinkUnavailableError,
)

log = logging.getLogger(__name__)


def fetch_player(comlink: SwgohComlink, allycode: int) -> dict | None:
    """Return the player, or None when the caller should try this player later."""
    try:
        return comlink.get_player(allycode=allycode)
    except SwgohComlinkRateLimitError as exc:
        # Refused before anything happened: wait as long as Comlink asked, then try once more.
        time.sleep(exc.retry_after or 5)
        return comlink.get_player(allycode=allycode)
    except SwgohComlinkUnavailableError:
        log.warning("Comlink is busy or not ready; try again later")
        return None
    except SwgohComlinkConnectionError as exc:
        # Also covers a connect timeout. The request never left this machine.
        log.error("Cannot reach Comlink at %s", exc.url)
        return None
    except SwgohComlinkTimeoutError as exc:
        # The request was sent, so Comlink may have answered too late. A fetch is safe to repeat.
        log.warning("%s /%s timed out", exc.method, exc.endpoint)
        return None
    except SwgohComlinkClientError as exc:
        # The same request will be rejected again.
        log.error("Comlink rejected the request (%s %s): %s", exc.status, exc.code, exc.detail)
        raise
    except SwgohComlinkException:
        log.exception("Unexpected Comlink failure")
        raise
```

If you would rather not write the rate-limit and unavailable branches, pass a
[`RetryPolicy`](retries.md): the client then does the waiting, and `fetch_player` only
sees the failure that is left after the last attempt.

## Argument errors

Checks on arguments run before anything is sent, so they raise at the line of the call:

```python
from swgoh_comlink import SwgohComlink, SwgohComlinkValueError

with SwgohComlink() as comlink:
    try:
        comlink.get_player(allycode=123)
    except SwgohComlinkValueError as exc:
        print(exc)  # Allycode must be a 9-digit number.
```

Because `SwgohComlinkValueError` is also a `ValueError`, code that caught `ValueError`
keeps working.
