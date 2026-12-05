# coding=utf-8
"""
Custom exceptions for swgoh_comlink
"""

from __future__ import annotations

import functools
import json
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ._http import httpx

__all__ = [
    "SwgohComlinkException",
    "SwgohComlinkDecodeError",
    "SwgohComlinkValueError",
    "SwgohComlinkTypeError",
    "SwgohComlinkHTTPError",
    "SwgohComlinkRateLimitError",
    "SwgohComlinkUnavailableError",
    "SwgohComlinkClientError",
    "SwgohComlinkTransportError",
    "SwgohComlinkConnectionError",
    "SwgohComlinkTimeoutError",
    "SwgohComlinkConnectTimeoutError",
]

# Error ``code`` values that mean "too many requests". Game error codes of the
# form ``GAME_<n>`` are deliberately absent: the number has been observed to
# differ between calls for the same message, so it identifies nothing.
_RATE_LIMIT_CODES = frozenset({"RATE_LIMITED"})

# The game's own rate refusal, passed through by comlink as an HTTP 502 with a
# body such as ``{"code": "GAME_6", "message": "Rate exceeded!"}``.
_RATE_LIMIT_TEXT = "rate exceeded"

# Longest body excerpt, in characters, that ``from_response`` puts in the
# exception message. The full body stays on ``exc.response``.
_MESSAGE_BODY_LIMIT = 512


class SwgohComlinkException(Exception):
    """Base class for exceptions in this module."""


class SwgohComlinkDecodeError(SwgohComlinkException, ValueError):
    """The service returned invalid UTF-8, JSON, or a non-object/non-array payload.

    Also a :class:`ValueError`: before this class existed, an undecodable response escaped as
    :class:`json.JSONDecodeError`, so handlers catching ``ValueError`` keep working.
    """


class SwgohComlinkValueError(SwgohComlinkException, ValueError):
    """Raised when an argument value is invalid."""


class SwgohComlinkTypeError(SwgohComlinkException, TypeError):
    """Raised when an argument type is invalid."""


class SwgohComlinkDeprecationWarning(FutureWarning):
    """Warns about deprecated behaviour that will be removed in the next major release.

    A ``FutureWarning`` subclass, so it is shown by default and can be filtered on its own.
    """


class SwgohComlinkHTTPError(SwgohComlinkException):
    """Raised when the comlink service answers with an HTTP error status.

    ``str(exc)`` is ``"HTTP {status}: {body}"``, and the exception is raised
    from the originating ``httpx2.HTTPStatusError``, so code that matched on the
    message or on ``SwgohComlinkException`` keeps working. A body longer than
    512 characters is cut to its first 512 characters in the message and
    followed by ``"… (N bytes total)"``; the full body stays available through
    :attr:`response`. Use :meth:`from_response` to build the most specific
    subclass for a response.

    Attributes:
        status: The HTTP status code.
        code: The ``code`` field of a JSON error body, when present. comlink
            error bodies have the shape ``{"code": ..., "message": ...}``.
            Codes of the form ``GAME_<n>`` vary between calls for the same
            failure, so match on the exception class rather than on them.
        detail: The ``message`` field of a JSON error body, or the raw body text
            when the body is not a JSON object. ``None`` when the body is empty.
        retry_after: Seconds the server asked the caller to wait, parsed from the
            ``Retry-After`` header (delta-seconds or HTTP-date form). ``None``
            when the header is absent or unreadable. The value is not clamped.
        response: The ``httpx2.Response`` that carried the error, if available.
    """

    def __init__(
        self,
        message: str,
        *,
        status: int,
        code: str | None = None,
        detail: str | None = None,
        retry_after: float | None = None,
        response: httpx.Response | None = None,
    ) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.detail = detail
        self.retry_after = retry_after
        self.response = response

    def __repr__(self) -> str:
        return f"{type(self).__name__}(status={self.status!r}, code={self.code!r}, detail={self.detail!r})"

    def __reduce__(self) -> tuple[Any, ...]:
        # The default reduce rebuilds the exception as ``cls(*self.args)``, which
        # omits the required ``status`` keyword. Pass it explicitly so pickle and
        # copy keep working; the remaining attributes travel in the state dict.
        return functools.partial(type(self), *self.args, status=self.status), (), self.__dict__

    @classmethod
    def from_response(cls, response: httpx.Response) -> SwgohComlinkHTTPError:
        """Build the most specific HTTP error for an error response.

        Classification, first match wins:

        1. :class:`SwgohComlinkRateLimitError`: HTTP 429, a ``RATE_LIMITED``
           code, or a message containing "Rate exceeded" (the game's own refusal,
           which comlink passes through as HTTP 502).
        2. :class:`SwgohComlinkUnavailableError`: HTTP 503.
        3. :class:`SwgohComlinkClientError`: any other 4xx status.
        4. :class:`SwgohComlinkHTTPError`: everything else (5xx).

        Classification and the ``code`` and ``detail`` attributes use the full
        body; only the message is truncated (see the class docstring).

        Args:
            response: The error response returned by ``httpx2``.

        Returns:
            An instance of the matching exception class. It is not raised.

        Examples:
            >>> import httpx2
            >>> err = SwgohComlinkHTTPError.from_response(
            ...     httpx2.Response(502, json={"code": "GAME_6", "message": "Rate exceeded!"})
            ... )
            >>> type(err).__name__, err.status, err.code, err.detail
            ('SwgohComlinkRateLimitError', 502, 'GAME_6', 'Rate exceeded!')
        """
        status = response.status_code
        body = response.text
        code, detail = _parse_error_body(body)
        error_cls = _classify(status, code, detail)
        return error_cls(
            f"HTTP {status}: {_truncate_body(body, len(response.content))}",
            status=status,
            code=code,
            detail=detail,
            retry_after=_parse_retry_after(response.headers.get("retry-after")),
            response=response,
        )


class SwgohComlinkRateLimitError(SwgohComlinkHTTPError):
    """Raised when a request was refused for exceeding a rate limit.

    Covers HTTP 429 from comlink and the game's own ``Rate exceeded!`` refusal,
    which arrives as HTTP 502. In both cases the call was not carried out, so
    re-issuing it after a pause is safe.
    """


class SwgohComlinkUnavailableError(SwgohComlinkHTTPError):
    """Raised on HTTP 503: comlink is busy or not ready and asks to be retried.

    comlink usually sends a short ``Retry-After`` with this status.
    """


class SwgohComlinkClientError(SwgohComlinkHTTPError):
    """Raised on a 4xx status other than 429: the request itself was rejected.

    Retrying the same request will not succeed.
    """


class SwgohComlinkTransportError(SwgohComlinkException):
    """Raised when a request and its response could not be exchanged with the service.

    Covers every network-level failure: the connection could not be made, it broke while the request or
    response was in transit, the server broke the HTTP protocol, a timeout ran out, the URL scheme is not
    supported, or redirects did not end. The subclasses identify failures to connect and timeouts; any other
    failure raises this class itself. The exception is raised from the HTTP package's own exception, which
    stays available as ``__cause__``.

    ``str(exc)`` names the method, the endpoint, the service and the kind of failure, followed by the HTTP
    package's message in parentheses when it has one, for example
    ``"POST /player to http://localhost:3000 failed: connection refused ([Errno 61] Connection refused)"``.
    It never contains credentials, headers or the request body.

    Attributes:
        method: The HTTP method of the request, such as ``"POST"``.
        endpoint: The endpoint, without its leading slash, such as ``"player"``. A stats request includes its
            query string, such as ``"api?flags=calcGP"``.
        url: The base URL the request was sent to, with any user name and password removed.
    """

    def __init__(self, message: str, *, method: str, endpoint: str, url: str) -> None:
        super().__init__(message)
        self.method = method
        self.endpoint = endpoint
        self.url = url

    def __repr__(self) -> str:
        return f"{type(self).__name__}(method={self.method!r}, endpoint={self.endpoint!r}, url={self.url!r})"

    def __reduce__(self) -> tuple[Any, ...]:
        # As for SwgohComlinkHTTPError: the default reduce would call ``cls(*self.args)`` without the required
        # keywords, so pass them explicitly for pickle and copy.
        rebuild = functools.partial(type(self), *self.args, method=self.method, endpoint=self.endpoint, url=self.url)
        return rebuild, (), self.__dict__


class SwgohComlinkConnectionError(SwgohComlinkTransportError):
    """Raised when no connection to the service could be established, so the request was never sent.

    Covers a refused connection, a host name that could not be resolved, a connect timeout and a timeout
    waiting for a free connection in the pool. Because the service never received the request, sending it
    again is safe; ``RetryPolicy(retry_connect_errors=True)`` makes the clients do so.
    """


class SwgohComlinkTimeoutError(SwgohComlinkTransportError):
    """Raised when a timeout of any kind ran out: connecting, sending the request or reading the response.

    A timeout after the request was sent (a read or write timeout) does not tell whether the service acted on
    the request, so the clients never retry it. Timeouts are set with the clients' ``timeout`` and
    ``game_data_timeout`` arguments.
    """


class SwgohComlinkConnectTimeoutError(SwgohComlinkConnectionError, SwgohComlinkTimeoutError):
    """Raised when connecting, or waiting for a pooled connection, timed out.

    Both a :class:`SwgohComlinkConnectionError` (the request was never sent) and a
    :class:`SwgohComlinkTimeoutError`, so a handler for either catches it.
    """


def _truncate_body(body: str, size: int) -> str:
    """Return ``body`` cut to ``_MESSAGE_BODY_LIMIT`` characters for a message.

    A cut body is followed by ``"… (size bytes total)"``, where ``size`` is the
    length of the raw response content.
    """
    if len(body) <= _MESSAGE_BODY_LIMIT:
        return body
    return f"{body[:_MESSAGE_BODY_LIMIT]}… ({size} bytes total)"


def _parse_error_body(body: str) -> tuple[str | None, str | None]:
    """Return ``(code, detail)`` from an error body.

    A JSON object yields its ``code`` and ``message`` fields; any other body
    yields no code and the raw text (or ``None`` when empty) as the detail.
    """
    try:
        parsed: Any = json.loads(body)
    except ValueError:
        return None, body.strip() or None
    if not isinstance(parsed, dict):
        return None, body.strip() or None
    code = parsed.get("code")
    message = parsed.get("message")
    # bool is an int subclass but never a meaningful error code.
    code_str = str(code) if isinstance(code, (str, int)) and not isinstance(code, bool) else None
    return code_str, message if isinstance(message, str) else None


def _classify(status: int, code: str | None, detail: str | None) -> type[SwgohComlinkHTTPError]:
    """Pick the exception class for an error response (see ``from_response``)."""
    if status == 429 or code in _RATE_LIMIT_CODES or _RATE_LIMIT_TEXT in (detail or "").casefold():
        return SwgohComlinkRateLimitError
    if status == 503:
        return SwgohComlinkUnavailableError
    if 400 <= status < 500:
        return SwgohComlinkClientError
    return SwgohComlinkHTTPError


def _parse_retry_after(value: str | None) -> float | None:
    """Seconds to wait from a ``Retry-After`` header value, or ``None`` if unreadable.

    Both forms allowed by RFC 9110 are accepted: delta-seconds and an HTTP-date.
    A date in the past yields ``0.0``.
    """
    if value is None:
        return None
    value = value.strip()
    try:
        seconds = float(value)
    except ValueError:
        try:
            when = parsedate_to_datetime(value)
        except (TypeError, ValueError, IndexError):
            return None
        if when.tzinfo is None:
            when = when.replace(tzinfo=UTC)
        return max((when - datetime.now(UTC)).total_seconds(), 0.0)
    # NaN fails every comparison, so ``seconds >= 0`` also rejects it.
    return seconds if seconds >= 0 and seconds != float("inf") else None
