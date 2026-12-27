# coding=utf-8
"""
Base class for swgoh-comlink interface providing shared logic for sync and async clients.
"""

from __future__ import annotations

import difflib
import functools
import hashlib
import hmac
import ipaddress
import logging
import math
import os
import re
import socket
import sys
import time
import types
import warnings
from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from json import JSONDecodeError, dumps, loads
from typing import Any, ClassVar, Generic, ParamSpec, Self, TypedDict, TypeVar
from urllib.parse import ParseResult, urlencode, urlparse, urlsplit, urlunparse, urlunsplit

from ._http import BACKEND, LEGACY_REASON, httpx
from .exceptions import (
    SwgohComlinkConnectionError,
    SwgohComlinkConnectTimeoutError,
    SwgohComlinkDecodeError,
    SwgohComlinkDeprecationWarning,
    SwgohComlinkException,
    SwgohComlinkHTTPError,
    SwgohComlinkTimeoutError,
    SwgohComlinkTransportError,
    SwgohComlinkTypeError,
    SwgohComlinkValueError,
)
from .helpers import Constants, DataItems
from .helpers._data_items import _items_wire_value
from .retry import RetryPolicy, _Admission, _no_release, _Pacer, _retry_step

logger = logging.getLogger(__name__)

# A swgoh-stats language code such as ``eng_us``. Nothing that matches can carry ``&``, ``#``, ``=`` or ``/``
# into the stats query string.
_LANGUAGE_CODE = re.compile(r"[A-Za-z]{2,3}_[A-Za-z]{2}")

__all__ = [
    "SwgohComlinkBase",
    "param_alias",
    "DEFAULT_TIMEOUT",
    "GAME_DATA_TIMEOUT",
    "DEFAULT_VERSION_CACHE_TTL",
]

# Keys whose values must be masked in logs, repr, and debug output.
_SENSITIVE_KEYS = frozenset({"secret_key", "access_key"})

# Environment variables holding the HMAC (access, secret) key pair. The generic names are deprecated and are
# read only when neither namespaced name is set, so a pair is never assembled from both namespaces.
_CREDENTIAL_ENV_VARS = ("COMLINK_ACCESS_KEY", "COMLINK_SECRET_KEY")
_DEPRECATED_CREDENTIAL_ENV_VARS = ("ACCESS_KEY", "SECRET_KEY")

DEFAULT_TIMEOUT: float = 120.0
GAME_DATA_TIMEOUT: float = 300.0
DEFAULT_VERSION_CACHE_TTL: float = 3600.0

# Indirection over the monotonic clock so tests can control cache expiry.
_now: Callable[[], float] = time.monotonic


class _PoolLimits(TypedDict, total=False):
    """Connection pool keyword for ``httpx2.Client`` / ``httpx2.AsyncClient``; empty keeps the httpx2 defaults."""

    limits: httpx.Limits


@dataclass(frozen=True)
class _CachedVersions:
    """Game data and localization bundle versions cached from a /metadata response.

    Fields are optional because mocked or unusual /metadata responses may omit
    either key; accessors raise only when the missing value is actually needed.
    """

    game: str | None
    language: str | None
    expires_at: float

    def require_game(self) -> str:
        if self.game is None:
            raise SwgohComlinkException("'latestGamedataVersion' was missing from the /metadata response.")
        return self.game

    def require_language(self) -> str:
        if self.language is None:
            raise SwgohComlinkException("'latestLocalizationBundleVersion' was missing from the /metadata response.")
        return self.language


@dataclass(frozen=True, slots=True)
class CachedEnums:
    """The ``get_enums()`` response cached on a client, with the game data version it was fetched under.

    ``get_enums()`` publishes a new record with a single assignment, so one record always holds an
    ``enums`` and a ``version`` from the same fetch. Read ``client.enums_cache`` once when both values
    must match: reading ``client.enums`` and then ``client.enums_version`` is two reads, and a refresh
    in another thread between them gives values from two different fetches.

    Attributes:
        enums: The cached response, or None before the first cached ``get_enums()`` call. It is shared
            with every caller that received it: copy it before changing it.
        version: The game data version ``enums`` was fetched under, or None.
    """

    enums: dict[str, Any] | None = None
    version: str | None = None


@dataclass(frozen=True, slots=True)
class _PreparedRequest:
    """One attempt at a request, ready to send: the method, URL path and httpx keyword arguments.

    ``stats`` picks the httpx client (``stats_client`` when set, else ``client``). ``limit`` is the response
    size limit named ``limit_name``; ``None`` reads the response in one go, any other value streams it.
    """

    method: str
    url: str
    kwargs: dict[str, Any]
    stats: bool
    limit_name: str
    limit: int | None


_P = ParamSpec("_P")
_R = TypeVar("_R")


def param_alias(param: str, alias: str) -> Callable[[Callable[_P, _R]], Callable[_P, _R]]:
    """Decorator to support legacy camelCase parameter aliases.

    Translates a keyword argument from *alias* to *param* so callers
    can use either spelling. When both are passed, *alias* wins.
    Passing *alias* emits a ``SwgohComlinkDeprecationWarning`` at the caller's frame when the function is
    called, so a coroutine function warns where the coroutine is created, not where it is awaited.
    Type checkers see the decorated function's own signature and return type, so the alias is a runtime-only
    spelling.
    """

    def decorator(func: Callable[_P, _R]) -> Callable[_P, _R]:
        message = (
            f"The {alias}= keyword of {getattr(func, '__name__', 'this method')}() is deprecated and will be removed "
            f"in v3; use {param}= instead."
        )

        @functools.wraps(func)
        def wrapper(*args: _P.args, **kwargs: _P.kwargs) -> _R:
            if alias not in kwargs:
                return func(*args, **kwargs)
            warnings.warn(
                message,
                SwgohComlinkDeprecationWarning,
                stacklevel=_stacklevel_outside_package(),
            )
            # The alias is not part of _P, so the renamed keywords no longer match it.
            renamed: dict[str, Any] = {key: value for key, value in kwargs.items() if key != alias}
            renamed[param] = kwargs[alias]
            untyped: Callable[..., _R] = func
            return untyped(*args, **renamed)

        return wrapper

    return decorator


class _DeprecatedMethodAlias(Generic[_P, _R]):
    """A class attribute that calls the method named like its target on the instance, after a deprecation warning.

    The method is looked up on the instance at call time, so a subclass that overrides the target is called
    through the alias too. The warning is emitted when the alias is called, which for a coroutine method is
    where the coroutine is created, not where it is awaited.

    The object stands in for a function: ``__wrapped__`` is the target, so ``inspect.signature`` reports the
    target's signature, and ``__code__``, ``__defaults__``, ``__kwdefaults__`` and ``__annotations__`` are the
    target's, so ``inspect.iscoroutinefunction`` and ``typing.get_type_hints`` give the same answer for the
    alias as for its target on every supported Python version.
    """

    def __init__(self, target: Callable[_P, _R]) -> None:
        if not isinstance(target, types.FunctionType):
            raise TypeError(f"a method alias needs a function, got {type(target).__name__}")
        self.__wrapped__ = target
        self._target = target
        self.__module__ = target.__module__
        self.__name__ = self.__qualname__ = target.__name__
        self.__doc__ = (
            f"Deprecated alias of ``{target.__name__}()``, removed in v3: call ``{target.__name__}()`` instead."
        )

    def __set_name__(self, owner: type, name: str) -> None:
        self.__name__ = name
        self.__qualname__ = f"{owner.__qualname__}.{name}"

    @property
    def __code__(self) -> types.CodeType:
        return self._target.__code__

    @property
    def __defaults__(self) -> tuple[Any, ...] | None:
        return self._target.__defaults__

    @property
    def __kwdefaults__(self) -> dict[str, Any] | None:
        return self._target.__kwdefaults__

    @property
    def __annotations__(self) -> dict[str, Any]:
        return self._target.__annotations__

    def __get__(self, instance: object, owner: type | None = None) -> Any:
        return self if instance is None else types.MethodType(self, instance)

    def __call__(self, *args: _P.args, **kwargs: _P.kwargs) -> _R:
        if not args:
            raise TypeError(f"{self.__qualname__}() missing the instance argument")
        warnings.warn(
            f"{self.__name__}() is deprecated and will be removed in v3; use {self._target.__name__}() instead.",
            SwgohComlinkDeprecationWarning,
            stacklevel=_stacklevel_outside_package(),
        )
        return getattr(args[0], self._target.__name__)(*args[1:], **kwargs)


def _deprecated_method_alias(target: Callable[_P, _R]) -> Callable[_P, _R]:
    """A deprecated camelCase alias of the method *target*, for a client class body: ``getPlayer = ...``.

    Type checkers see *target*'s own signature and return type. See :class:`_DeprecatedMethodAlias`.
    """
    return _DeprecatedMethodAlias(target)


def _url_host(host: str | None) -> str:
    """*host* as it is written in a URL: an IPv6 literal goes in brackets, anything else is unchanged."""
    if host and not host.startswith("["):
        try:
            ipaddress.IPv6Address(host.partition("%")[0])
        except ValueError:
            return host
        return f"[{host}]"
    return str(host)


def _netloc_with_port(parsed: ParseResult, port: int) -> str:
    """The network location of *parsed* with its port set to *port*, keeping any ``user:password@``."""
    userinfo, at, _ = parsed.netloc.rpartition("@")
    return f"{userinfo}{at}{_url_host(parsed.hostname)}:{port}"


def sanitize_url(url: str) -> str:
    """Make sure provided URL is in the expected format and return sanitized."""
    url = url.strip("/")
    if url.startswith("https"):
        parsed = urlparse(url)
        if parsed.port is None:
            url = urlunparse(parsed._replace(netloc=_netloc_with_port(parsed, 443)))
    return url


def _sanitized(name: str, url: str) -> str:
    """``sanitize_url(url)``; a value the standard library cannot split raises a library error instead."""
    try:
        return sanitize_url(url)
    except ValueError:
        # The standard library's text quotes the part it could not read, which may be part of a password.
        raise SwgohComlinkValueError(f"{name} {_redact_userinfo(url)!r} is not a valid URL") from None


def _check_service_url(url: str, url_base: str) -> None:
    """Raise unless the ``url`` argument *url* names a host and *url_base*, built from it, is an http(s) URL.

    Both are checked: ``port`` rebuilds the URL around its host name, which turns a URL without one into
    ``http://None:<port>``.
    """
    try:
        has_host = urlsplit(url).hostname is not None
    except ValueError:
        has_host = False
    parsed = _parse_url("url", url_base)
    if has_host and parsed.scheme in ("http", "https") and parsed.host:
        return
    shown = _redact_userinfo(url)
    candidate = shown.strip()
    hint = ""
    # No suggestion when the redaction may have removed more than credentials: it would name the wrong host.
    unambiguous = _WELL_FORMED_USERINFO.sub(r"\1", url, count=1) == shown
    if unambiguous and candidate and "://" not in candidate and not candidate.startswith("/"):
        hint = f" If the scheme is missing, pass 'http://{candidate.rstrip('/')}'."
    raise SwgohComlinkValueError(
        f"url must be an http or https URL with a host, such as 'http://localhost:3000'; got {shown!r}.{hint}"
    )


def _parse_url(name: str, url: str) -> httpx.URL:
    """*url* parsed as the HTTP clients parse their base URL; an unparseable one raises a library error."""
    try:
        return httpx.URL(url)
    except httpx.InvalidURL as exc:
        shown = _redact_userinfo(url)
        if _WELL_FORMED_USERINFO.sub(r"\1", url, count=1) == shown:
            raise SwgohComlinkValueError(f"{name} {shown!r} is not a valid URL: {exc}") from exc
        # The credentials did not parse as such (a password holding "/", "?" or "#"), so the library's own text
        # may quote part of them: leave it out, along with the exception that carries it.
        raise SwgohComlinkValueError(f"{name} {shown!r} is not a valid URL") from None


# An optional ``scheme://`` (or ``//``), then everything up to the LAST ``@``. Unlike ``urlsplit``, this finds
# credentials in a value with no scheme, such as ``user:secret@host:3000`` (``user:`` is not taken for a scheme
# because no ``//`` follows it), and in one whose password holds an unencoded ``/``, ``?`` or ``#``. It is used only
# on values that are being rejected, where hiding too much is better than showing a password.
_USERINFO = re.compile(r"^(\s*(?:(?:[A-Za-z][A-Za-z0-9+.-]*:)?//)?).*@", re.DOTALL)
# The same, for credentials that end before the first ``/``, ``?`` or ``#``, as valid ones do.
_WELL_FORMED_USERINFO = re.compile(r"^(\s*(?:(?:[A-Za-z][A-Za-z0-9+.-]*:)?//)?)[^/?#]*@")


def _redact_userinfo(url: str) -> str:
    """*url* with everything up to its last ``@`` removed, for an error message about a URL being rejected."""
    return _USERINFO.sub(r"\1", url, count=1)


def _without_userinfo(url: str) -> str:
    """*url* with any ``user:password@`` removed, so it can be shown in a message."""
    parts = urlsplit(url)
    if "@" not in parts.netloc:
        return url
    return urlunsplit(parts._replace(netloc=parts.netloc.rpartition("@")[2]))


def _type_name(value: object) -> str:
    """The type of *value* as a reader would import it, such as ``httpx.Timeout`` (private submodules dropped)."""
    cls = type(value)
    if cls.__module__ == "builtins":
        return cls.__qualname__
    public = [part for part in cls.__module__.split(".") if not part.startswith("_")]
    return ".".join([*public, cls.__qualname__])


def _check_timeout(name: str, value: object) -> float | httpx.Timeout | None:
    """Validate a timeout argument: ``None``, a finite positive number of seconds, or a ``Timeout`` of the backend.

    A ``Timeout`` is passed through as given. An ``int`` is compared without converting it, so one too large to
    be a float is rejected here rather than escaping as ``OverflowError``.
    """
    if value is None or isinstance(value, httpx.Timeout):
        return value
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise SwgohComlinkTypeError(
            f"{name} must be a number, None or an instance of {httpx.__name__}.Timeout, got {_type_name(value)}."
        )
    finite = value <= sys.float_info.max if isinstance(value, int) else math.isfinite(value)
    if not (finite and value > 0):
        raise SwgohComlinkValueError(f"{name} must be a finite, positive number of seconds.")
    return value


# How each transport failure of the HTTP package is reported, most specific first: the library class and the
# kind of failure named in the message. ``None`` lets ``_connect_failure`` name it from the underlying error.
_TRANSPORT_FAILURES: tuple[tuple[type[Exception], type[SwgohComlinkTransportError], str | None], ...] = (
    (httpx.ConnectTimeout, SwgohComlinkConnectTimeoutError, "timed out connecting"),
    (httpx.PoolTimeout, SwgohComlinkConnectTimeoutError, "timed out waiting for a free connection in the pool"),
    (httpx.ConnectError, SwgohComlinkConnectionError, None),
    (httpx.ReadTimeout, SwgohComlinkTimeoutError, "timed out waiting for the response"),
    (httpx.WriteTimeout, SwgohComlinkTimeoutError, "timed out sending the request"),
    (httpx.TimeoutException, SwgohComlinkTimeoutError, "timed out"),
    (httpx.ReadError, SwgohComlinkTransportError, "connection broke while reading the response"),
    (httpx.WriteError, SwgohComlinkTransportError, "connection broke while sending the request"),
    (httpx.RemoteProtocolError, SwgohComlinkTransportError, "the server broke the HTTP protocol"),
    (httpx.LocalProtocolError, SwgohComlinkTransportError, "the request could not be sent over HTTP"),
    (httpx.UnsupportedProtocol, SwgohComlinkTransportError, "unsupported URL scheme"),
    (httpx.ProxyError, SwgohComlinkTransportError, "proxy error"),
    (httpx.TooManyRedirects, SwgohComlinkTransportError, "too many redirects"),
    (httpx.DecodingError, SwgohComlinkTransportError, "the response body could not be decoded"),
)


def _connect_failure(error: BaseException) -> str:
    """Name why a connection could not be made, from the OS error behind the HTTP package's ``ConnectError``."""
    seen: set[int] = set()
    cause: BaseException | None = error
    while cause is not None and id(cause) not in seen:
        seen.add(id(cause))
        if isinstance(cause, ConnectionRefusedError):
            return "connection refused"
        if isinstance(cause, socket.gaierror):
            return "host name could not be resolved"
        cause = cause.__cause__ or cause.__context__
    return "could not connect"


def _transport_failure(error: Exception, method: str, endpoint: str, url: str) -> SwgohComlinkTransportError:
    """The library exception for *error*, a transport failure of the HTTP package on ``method /endpoint`` to *url*.

    *url* must already be free of credentials. The message ends with the HTTP package's own text, when it has any.
    """
    error_cls, kind = SwgohComlinkTransportError, "request failed"
    for library_cls, mapped_cls, mapped_kind in _TRANSPORT_FAILURES:
        if isinstance(error, library_cls):
            error_cls, kind = mapped_cls, mapped_kind or _connect_failure(error)
            break
    detail = str(error).strip()
    message = f"{method} /{endpoint} to {url} failed: {kind}" + (f" ({detail})" if detail else "")
    return error_cls(message, method=method, endpoint=endpoint, url=url)


# Directory of this package, so a warning can be attributed to the first frame outside it.
_PACKAGE_DIR = os.path.dirname(os.path.abspath(__file__)) + os.sep


def _stacklevel_outside_package() -> int:
    """The ``stacklevel`` that makes the calling function's warning point at the first frame outside the package.

    A fixed number assumes a fixed call depth, which a subclass's ``__init__`` breaks: a subclass defined in
    the package adds a frame, and a fixed level would blame its constructor instead of the code that built
    the client.
    ``warnings.warn(skip_file_prefixes=...)`` does this natively but needs Python 3.12.
    """
    frame = sys._getframe(1)  # the function about to warn: stacklevel 1
    level = 1
    while frame is not None and frame.f_code.co_filename.startswith(_PACKAGE_DIR):
        frame = frame.f_back
        level += 1
    return level


def _warn_legacy_backend() -> None:
    """Warn, at the caller's frame, that the deprecated legacy ``httpx`` package is in use."""
    if BACKEND == "httpx":
        warnings.warn(
            f"swgoh_comlink is using the legacy 'httpx' package ({LEGACY_REASON}). This is deprecated and will be "
            "removed in v3; install httpx2 (the default dependency) and unset SWGOH_COMLINK_HTTP_BACKEND.",
            SwgohComlinkDeprecationWarning,
            stacklevel=_stacklevel_outside_package(),
        )


def _unrecognised_items_message(items: str) -> str:
    """The warning text for an ``items`` name that matches no collection, with the closest valid names."""
    by_folded = {name.casefold(): name for name in Constants.get_names()}
    close = dict.fromkeys(by_folded[m] for m in difflib.get_close_matches(items.casefold(), by_folded, n=3))
    hint = f" Did you mean: {', '.join(close)}?" if close else ""
    return (
        f"items={items!r} is not a recognised game data collection name, so ALL collections are being fetched "
        f"(items=-1), which is a very large response.{hint} Passing an unrecognised name will raise an error in v3."
    )


_LIMITS_FIELDS = ("max_connections", "max_keepalive_connections", "keepalive_expiry")


def _coerce_limits(limits: object) -> httpx.Limits | None:
    """*limits* as the active backend's ``Limits``; a legacy ``httpx.Limits`` on httpx2 is converted with a warning."""
    if limits is None or isinstance(limits, httpx.Limits):
        return limits
    package = type(limits).__module__.partition(".")[0]
    if (
        type(limits).__name__ == "Limits"
        and package in ("httpx", "httpx2")
        and all(hasattr(limits, name) for name in _LIMITS_FIELDS)
    ):
        if package == "httpx":
            warnings.warn(
                "Passing an httpx.Limits is deprecated and will stop working in v3; pass httpx2.Limits instead.",
                SwgohComlinkDeprecationWarning,
                stacklevel=_stacklevel_outside_package(),
            )
        return httpx.Limits(**{name: getattr(limits, name) for name in _LIMITS_FIELDS})
    raise SwgohComlinkTypeError(f"limits must be an httpx2.Limits or None, got {type(limits).__name__}.")


def _is_plain_http_remote(url: str) -> bool:
    """Whether *url* is plain ``http`` to a host other than ``localhost``, ``127.0.0.0/8`` or ``::1``."""
    parsed = urlparse(url)
    if parsed.scheme.lower() != "http":
        return False
    host = (parsed.hostname or "").rstrip(".")
    if host == "localhost":
        return False
    try:
        return not ipaddress.ip_address(host).is_loopback
    except ValueError:  # a host name; resolving it would need a DNS lookup
        return True


def _check_size_limit(name: str, value: int | None) -> int | None:
    """Validate a response size limit argument: ``None`` or a positive ``int``."""
    if value is None:
        return None
    if not isinstance(value, int) or isinstance(value, bool):
        raise SwgohComlinkTypeError(f"{name} must be an int or None, got {type(value).__name__}.")
    if value <= 0:
        raise SwgohComlinkValueError(f"{name} must be a positive number of bytes or None.")
    return value


def _declared_length(headers: httpx.Headers) -> int | None:
    """The ``Content-Length`` header as an ``int``, or ``None`` when absent or unreadable."""
    try:
        return int(headers["content-length"])
    except (KeyError, ValueError):
        return None


def _bounded_error_response(response: httpx.Response, body: bytes) -> httpx.Response:
    """A copy of a streamed error *response* carrying *body*, its decoded and possibly cut-short content.

    The transfer headers are dropped because they described the encoded body, not *body*.
    """
    headers = [
        (name, value)
        for name, value in response.headers.multi_items()
        if name.lower() not in ("content-encoding", "content-length", "transfer-encoding")
    ]
    extensions = {key: value for key, value in response.extensions.items() if key in ("http_version", "reason_phrase")}
    return httpx.Response(
        response.status_code, headers=headers, content=body, request=response.request, extensions=extensions
    )


def _lookup_name(kind: str, table: dict[str, int], name: str) -> int:
    """Return ``table[name.lower()]``, or raise a library error listing the valid names.

    Args:
        kind: What the name identifies (``"league"`` or ``"division"``), for the message.
        table: Mapping of lower-case names to wire values, such as ``Constants.LEAGUES``.
        name: The caller-supplied name. Matching ignores case.

    Raises:
        SwgohComlinkValueError: ``name`` is not a key of ``table``.
    """
    try:
        return table[name.lower()]
    except KeyError:
        raise SwgohComlinkValueError(f"Unknown {kind} {name!r}. Valid {kind} names: {', '.join(table)}") from None


def _replace_port(url: str, port: int) -> str:
    """Return *url* with its port set to *port*, keeping its scheme, credentials and host."""
    parsed = urlparse(url)
    return urlunparse(parsed._replace(netloc=_netloc_with_port(parsed, port)))


def _with_port(name: str, url: str, port: int) -> str:
    """``_replace_port(url, port)``; a value the standard library cannot split raises a library error instead."""
    try:
        return _replace_port(url, port)
    except ValueError:
        raise SwgohComlinkValueError(f"{name} {_redact_userinfo(url)!r} is not a valid URL") from None


class SwgohComlinkBase:
    """Base class for comlink-python interface and supported methods.

    This base class is meant to be inherited by extension classes providing
    synchronous and asynchronous HTTP transport implementations.

    Direct instantiation is prevented; use ``SwgohComlink`` or ``SwgohComlinkAsync``.
    """

    __comlink_type__: str | None = None
    PROTOCOL = "http"
    # Retry log messages go to the client module's logger, as they did before the retry core moved here.
    _log: ClassVar[logging.Logger] = logger

    @staticmethod
    def _mask(value: str | None, visible: int = 4) -> str:
        """Return a masked version of a sensitive string.

        Shows up to *visible* leading characters followed by ``***``.
        Returns ``"None"`` when the value is ``None``.
        """
        if value is None:
            return "None"
        if len(value) <= visible:
            return "***"
        return value[:visible] + "***"

    def __repr__(self) -> str:
        cls_name = type(self).__name__
        return (
            f"{cls_name} version {self.__version__!r} ("
            f"url={_without_userinfo(self.url_base)!r}, "
            f"hmac={self.hmac}, "
            f"access_key={self._mask(self.access_key)!r}, "
            f"secret_key={self._mask(self.secret_key)!r})"
        )

    def __new__(cls, *args: Any, **kwargs: Any) -> Self:
        """Prevent instances of this base class from being created directly."""
        if cls is SwgohComlinkBase:
            raise TypeError(f"Only subclasses of '{cls.__name__}' may be instantiated.")
        return super().__new__(cls)

    def __init__(
        self,
        url: str = "http://localhost:3000",
        stats_url: str = "http://localhost:3223",
        access_key: str | None = None,
        secret_key: str | None = None,
        host: str | None = None,
        port: int | None = None,
        stats_port: int | None = None,
        verify_ssl: bool = True,
        version_cache_ttl: float = DEFAULT_VERSION_CACHE_TTL,
        *,
        retry: RetryPolicy | None = None,
        max_response_bytes: int | None = None,
        max_game_data_bytes: int | None = None,
        limits: httpx.Limits | None = None,
        timeout: float | httpx.Timeout | None = None,
        game_data_timeout: float | httpx.Timeout | None = None,
    ):
        from swgoh_comlink import version

        self.__version__ = version
        self.url_base = _sanitized("url", url)
        self.stats_url_base = _sanitized("stats_url", stats_url)
        self.hmac = False
        self.verify_ssl = verify_ssl
        # NaN fails the >= comparison, so it is rejected here along with negatives.
        if not version_cache_ttl >= 0:
            raise SwgohComlinkValueError("version_cache_ttl must be a non-negative number of seconds.")
        self.version_cache_ttl = version_cache_ttl
        self._version_cache: _CachedVersions | None = None
        # The last get_enums() response and the game data version it was fetched under, in one record
        # (see enums_cache).
        self._enums_cache = CachedEnums()
        if retry is not None and not isinstance(retry, RetryPolicy):
            raise SwgohComlinkTypeError(f"retry must be a RetryPolicy or None, got {type(retry).__name__}.")
        self.retry_policy = retry
        self._pacer = _Pacer(retry.min_interval, retry.unpaced_endpoints) if retry is not None else None
        self.max_response_bytes = _check_size_limit("max_response_bytes", max_response_bytes)
        self.max_game_data_bytes = _check_size_limit("max_game_data_bytes", max_game_data_bytes)
        self.timeout = _check_timeout("timeout", timeout)
        self.game_data_timeout = _check_timeout("game_data_timeout", game_data_timeout)
        _warn_legacy_backend()
        limits = _coerce_limits(limits)
        self.limits = limits
        # Both clients splat this into every HTTP client they build, so their pools always match.
        # Empty when limits is None, which leaves the httpx2 defaults (5 s idle keep-alive) in place.
        self._pool_limits: _PoolLimits = {} if limits is None else {"limits": limits}

        # host replaces url and stats_url outright; port and stats_port alone replace only their ports
        if host:
            # Formatted as the f-string did before brackets were added, so a non-str host (such as an
            # ipaddress object) still works.
            host_text = _url_host(format(host))
            self.url_base = self.PROTOCOL + f"://{host_text}:{3000 if port is None else port}"
            self.stats_url_base = self.PROTOCOL + f"://{host_text}:{3223 if stats_port is None else stats_port}"
        else:
            # stats_url is left unchecked: many callers never use the stats service, and an unusable value only
            # fails when a stats call is made.
            if port is not None:
                self.url_base = _with_port("url", self.url_base, port)
            _check_service_url(url, self.url_base)
            if stats_port is not None:
                self.stats_url_base = _with_port("stats_url", self.stats_url_base, stats_port)
        # The HTTP clients parse these when they are built; fail here with a library error instead.
        _parse_url("url", self.url_base)
        _parse_url("stats_url", self.stats_url_base)

        self.access_key, self.secret_key = self._resolve_credentials(access_key, secret_key)
        if self.access_key and self.secret_key:
            self.hmac = True
            if plain := [url for url in (self.url_base, self.stats_url_base) if _is_plain_http_remote(url)]:
                logger.warning(
                    "HMAC signing is on but %s uses plain HTTP to a non-loopback host. Signing does not protect "
                    "responses from being altered in transit or stop signed requests from being replayed; use "
                    "https or a private network.",
                    " and ".join(_without_userinfo(url) for url in plain),
                )
        elif self.access_key or self.secret_key:
            present, missing = ("access_key", "secret_key") if self.access_key else ("secret_key", "access_key")
            logger.warning(
                "HMAC signing is off: %s is set but %s is not. Pass both keys, or set both %s and %s.",
                present,
                missing,
                *_CREDENTIAL_ENV_VARS,
            )

    @staticmethod
    def _resolve_credentials(access_key: str | None, secret_key: str | None) -> tuple[str | None, str | None]:
        """Return the HMAC (access, secret) keys: constructor arguments first, then the environment.

        Emits one ``SwgohComlinkDeprecationWarning`` when a key is taken from ``ACCESS_KEY`` or ``SECRET_KEY``.
        """
        env_names = _CREDENTIAL_ENV_VARS
        env_values = [os.environ.get(name) or None for name in env_names]
        if not any(env_values):
            env_names = _DEPRECATED_CREDENTIAL_ENV_VARS
            env_values = [os.environ.get(name) or None for name in env_names]
        args = (access_key or None, secret_key or None)
        if env_names is _DEPRECATED_CREDENTIAL_ENV_VARS and (
            used := [name for name, arg, value in zip(env_names, args, env_values, strict=True) if value and not arg]
        ):
            warnings.warn(
                f"Reading HMAC keys from {' and '.join(used)} is deprecated and will be removed in v3. "
                f"Set {' and '.join(_CREDENTIAL_ENV_VARS)} instead.",
                SwgohComlinkDeprecationWarning,
                stacklevel=_stacklevel_outside_package(),
            )
        access, secret = (arg or value for arg, value in zip(args, env_values, strict=True))
        return access, secret

    @property
    def _client_timeout(self) -> float | httpx.Timeout:
        """The timeout the HTTP clients are built with: ``timeout``, or ``DEFAULT_TIMEOUT`` when it is None."""
        return DEFAULT_TIMEOUT if self.timeout is None else self.timeout

    @property
    def _data_timeout(self) -> float | httpx.Timeout:
        """The timeout of a ``/data`` request: ``game_data_timeout``, or ``GAME_DATA_TIMEOUT`` when it is None."""
        return GAME_DATA_TIMEOUT if self.game_data_timeout is None else self.game_data_timeout

    def _transport_error(self, error: Exception, method: str, endpoint: str, stats: bool) -> SwgohComlinkTransportError:
        """The library exception for *error*, a transport failure of the HTTP package on one attempt."""
        url = _without_userinfo(self.stats_url_base if stats else self.url_base)
        return _transport_failure(error, method, endpoint, url)

    def _size_limit(self, endpoint: str, stats: bool) -> tuple[str, int | None]:
        """The name and value of the response size limit for *endpoint*: ``/data`` has its own."""
        if endpoint == "data" and not stats:
            return "max_game_data_bytes", self.max_game_data_bytes
        return "max_response_bytes", self.max_response_bytes

    @staticmethod
    def _too_large(endpoint: str, limit_name: str, limit: int, declared: int | None = None) -> SwgohComlinkValueError:
        """The error for a response from *endpoint* larger than *limit* bytes."""
        size = f"declares {declared} bytes, over" if declared is not None else "is over"
        return SwgohComlinkValueError(
            f"Response from /{endpoint} {size} {limit_name} ({limit} bytes). "
            f"Raise {limit_name}, or set it to None to remove the limit."
        )

    def _pace_delay(self, endpoint: str, stats: bool) -> float:
        """Reserve the next call slot for *endpoint* and return the seconds to wait for it.

        Always ``0.0`` unless the client's retry policy sets ``min_interval``.
        """
        return self._pace_slot(endpoint, stats)[0]

    def _pace_slot(self, endpoint: str, stats: bool) -> tuple[float, Callable[[], None]]:
        """Like :meth:`_pace_delay`, also returning a callable that gives the slot back if it goes unused."""
        if self._pacer is None:
            return 0.0, _no_release
        name = endpoint.split("?", 1)[0]
        return self._pacer.reserve_slot(f"{'stats' if stats else 'comlink'}:{name}", name)

    def _hold_changed(self, endpoint: str, stats: bool, deadline: float) -> bool:
        """Whether a rate hold on *endpoint* now ends after *deadline*, the time a caller was due to send.

        A refusal can land while a queued caller sleeps toward its slot; ``True`` tells it to requeue.
        """
        if self._pacer is None:
            return False
        name = endpoint.split("?", 1)[0]
        return self._pacer.held_after(f"{'stats' if stats else 'comlink'}:{name}", name, deadline)

    def _hold_endpoint(self, endpoint: str, stats: bool, seconds: float) -> bool:
        """Hold back calls to *endpoint* for *seconds*; return ``False`` when the caller must wait it out itself."""
        if self._pacer is None:
            return False
        name = endpoint.split("?", 1)[0]
        return self._pacer.hold(f"{'stats' if stats else 'comlink'}:{name}", name, seconds)

    def _construct_request_headers(
        self,
        method: str,
        endpoint: str,
        payload: dict[str, Any] | list[Any] | None = None,
        *,
        body: bytes | None = None,
    ) -> dict[str, str]:
        """Create HTTP request headers with optional HMAC authentication.

        Args:
            method: HTTP method (e.g. ``"GET"`` or ``"POST"``).
            endpoint: API endpoint path.
            payload: JSON body for the request.

        Returns:
            Dictionary of HTTP headers.
        """
        req_headers: dict[str, str] = {}
        if self.hmac:
            req_time = str(int(time.time() * 1000))
            req_headers = {"X-Date": f"{req_time}"}
            if self.secret_key is None:
                raise SwgohComlinkException("HMAC signing is enabled but secret_key is not set.")
            hmac_obj = hmac.new(key=self.secret_key.encode(), digestmod=hashlib.sha256)
            hmac_obj.update(req_time.encode())
            hmac_obj.update(method.upper().encode())
            hmac_obj.update(f"/{endpoint}".encode())
            # Sign the exact serialized bytes used by the transport. Signing a separate
            # re-serialization drifted from the wire twice: an empty dict hashed as `""`
            # (HTTP 403 HMACValidationError on every empty-payload POST), and non-ASCII
            # text hashed as `\uXXXX` escapes while httpx sent raw UTF-8 (HTTP 401).
            # Only a bodiless request (GET, payload=None) hashes the JSON empty string.
            if body is None:
                body = self._serialize_payload(payload) if payload is not None else dumps("").encode()
            # NOTE: MD5 is used here because the comlink service (JavaScript) requires it for
            # HMAC payload verification. This is a protocol constraint, not a security choice.
            payload_hash_digest = hashlib.md5(body).hexdigest()  # noqa: S324
            hmac_obj.update(payload_hash_digest.encode())
            hmac_digest = hmac_obj.hexdigest()
            req_headers["Authorization"] = f"HMAC-SHA256 Credential={self.access_key},Signature={hmac_digest}"
        return req_headers

    @staticmethod
    def _serialize_payload(payload: dict[str, Any] | list[Any]) -> bytes:
        """Serialize once for both authentication and transport.

        Matches JavaScript's ``JSON.stringify``: compact separators, raw UTF-8 and no NaN/Infinity.
        """
        try:
            return dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode("utf-8")
        except ValueError as exc:
            raise SwgohComlinkValueError(f"Request payload cannot be sent as JSON: {exc}") from exc

    # ── Sans-I/O request core ────────────────────────────────────────────
    #
    # Each client's _request is a short loop over these: admit the attempt (sleeping the waits _admission
    # hands out), send it, and on an HTTP error or a failure to connect ask _retry_wait whether to go round
    # again. Only sending, sleeping and cancellation differ between the runtimes, so only they live in the
    # clients.

    def _prepare_request(
        self,
        method: str,
        endpoint: str,
        payload: dict[str, Any] | list[Any] | None,
        stats: bool,
        timeout: float | httpx.Timeout | None,
    ) -> _PreparedRequest:
        """Build one attempt. Headers, including the HMAC signature, are rebuilt for every attempt."""
        method = method.upper()
        body = self._serialize_payload(payload) if method != "GET" and payload is not None else None
        kwargs: dict[str, Any] = {"headers": self._construct_request_headers(method, endpoint, payload, body=body)}
        if timeout is not None:
            kwargs["timeout"] = timeout
        if method != "GET":
            kwargs["content"] = body
        limit_name, limit = self._size_limit(endpoint, stats)
        return _PreparedRequest(method, f"/{endpoint}", kwargs, stats, limit_name, limit)

    @staticmethod
    def _interpret_response(
        response: httpx.Response, content: bytes, decode: Callable[[bytes], Any] | None = None
    ) -> Any:
        """Turn a received *response* and its body *content* into the decoded JSON object or array.

        With *decode*, the body is handed to it instead and its result is returned: the typed path behind
        the clients' ``decode_as=`` argument (see ``_typed.body_decoder``).

        Raises:
            SwgohComlinkHTTPError: The response has an HTTP error status (subclass by kind of error).
            SwgohComlinkDecodeError: The body is not UTF-8 JSON, or not a JSON object or array; with *decode*,
                the body does not match the type being decoded into.
        """
        try:
            response.raise_for_status()
        except httpx.HTTPStatusError as e:
            raise SwgohComlinkHTTPError.from_response(e.response) from e
        if decode is not None:
            return decode(content)
        try:
            decoded = loads(content.decode("utf-8"))
        except (JSONDecodeError, UnicodeDecodeError) as e:
            raise SwgohComlinkDecodeError("Unable to decode the service response as UTF-8 JSON.") from e
        if not isinstance(decoded, (dict, list)):
            raise SwgohComlinkDecodeError("Expected a JSON object or array in the service response.")
        return decoded

    def _admission(self, endpoint: str, stats: bool, extra: float) -> _Admission:
        """Reserve a slot for one attempt at *endpoint*, *extra* seconds later than pacing alone would."""
        return _Admission(
            endpoint,
            extra,
            lambda: self._pace_slot(endpoint, stats),
            lambda deadline: self._hold_changed(endpoint, stats, deadline),
            self._log,
        )

    def _retry_wait(
        self, error: SwgohComlinkHTTPError | SwgohComlinkTransportError, attempt: int, endpoint: str, stats: bool
    ) -> float | None:
        """Decide what follows attempt *attempt* at *endpoint* failing with *error*.

        Returns ``None`` when the client must re-raise *error*, otherwise the seconds to carry into the next
        attempt's admission. A rate refusal on a paced endpoint holds the endpoint for the retry delay
        instead, so only the jitter is carried and every caller waits out the hold together.
        """
        policy = self.retry_policy
        if policy is None:
            return None
        step = _retry_step(policy, error, attempt)
        if step is None:
            if attempt > 1:
                self._log.info("%s on %s; giving up after %d attempts", type(error).__name__, endpoint, attempt)
            return None
        self._log.info(
            "%s on %s (attempt %d of %d); retrying in %.1fs",
            type(error).__name__,
            endpoint,
            attempt,
            policy.attempts,
            step.delay,
        )
        held = step.hold and self._hold_endpoint(endpoint, stats, step.delay)
        return policy.jitter_extra(step.delay) + (0.0 if held else step.delay)

    # ── Version cache ────────────────────────────────────────────────────

    def invalidate_version_cache(self) -> None:
        """Discard the cached game/localization versions so the next lookup re-fetches /metadata."""
        self._version_cache = None

    def _cached_versions(self) -> _CachedVersions | None:
        """Return the cached version entry when caching is enabled and the entry is fresh."""
        cached = self._version_cache
        if cached is None or _now() >= cached.expires_at:
            return None
        return cached

    def _store_versions(self, game: str | None, language: str | None) -> _CachedVersions:
        """Build a version entry from *game* and *language* and cache it when caching applies."""
        entry = _CachedVersions(game=game, language=language, expires_at=_now() + self.version_cache_ttl)
        if self.version_cache_ttl > 0 and (game is not None or language is not None):
            self._version_cache = entry
        return entry

    @staticmethod
    def _versions_from_metadata(metadata: Mapping[str, Any]) -> tuple[str | None, str | None]:
        """Extract the (game, language) version strings from a /metadata response, if present."""
        game = metadata.get("latestGamedataVersion")
        language = metadata.get("latestLocalizationBundleVersion")
        return str(game) if game else None, str(language) if language else None

    # ── Static payload builders ──────────────────────────────────────────

    @staticmethod
    def _get_player_payload(
        allycode: str | int | None = None, player_id: str | None = None, enums: bool = False
    ) -> dict[str, Any]:
        """Build payload for get_player functions.

        Args:
            allycode: player allyCode
            player_id: player game ID
            enums: boolean

        Returns:
            The constructed payload.

        Raises:
            SwgohComlinkValueError: If neither allycode nor player_id is provided.
        """
        if not allycode and not player_id:
            raise SwgohComlinkValueError("Either 'allycode' or 'player_id' must be provided.")
        payload: dict[str, Any] = {"payload": {}, "enums": enums}
        if player_id:
            payload["payload"]["playerId"] = str(player_id)
        else:
            code_str = str(allycode).replace("-", "")
            if not code_str.isdigit() or len(code_str) != 9:
                raise SwgohComlinkValueError("Allycode must be a 9-digit number.")
            payload["payload"]["allyCode"] = code_str
        return payload

    @staticmethod
    def _build_game_data_payload(
        game_version: str,
        include_pve_units: bool = True,
        request_segment: int = 0,
        enums: bool = False,
        items: str | int | DataItems | None = None,
        device_platform: str = "Android",
    ) -> dict[str, Any]:
        """Build payload for get_game_data().

        Raises:
            SwgohComlinkValueError: If request_segment is out of range.
        """
        inner_payload: dict[str, Any] = {
            "version": f"{game_version}",
            "devicePlatform": device_platform,
            "includePveUnits": include_pve_units,
        }
        payload: dict[str, Any] = {"payload": inner_payload, "enums": enums}
        if items:
            if isinstance(items, int):
                # Direct integer (e.g. from IntFlag arithmetic)
                inner_payload["items"] = _items_wire_value(items)
            elif items.lstrip("-").isdigit():
                # Numeric string — pass through as-is
                inner_payload["items"] = items
            else:
                # Named constant — resolve via Constants lookup
                resolved = Constants.get(items)
                if resolved is None:
                    warnings.warn(
                        _unrecognised_items_message(items),
                        SwgohComlinkDeprecationWarning,
                        stacklevel=_stacklevel_outside_package(),
                    )
                inner_payload["items"] = resolved or "-1"
        else:
            if request_segment < 0 or request_segment > 4:
                raise SwgohComlinkValueError(
                    "Invalid argument. <request_segment> should be an integer between 0 and 4, inclusive."
                )
            inner_payload["requestSegment"] = request_segment
        return payload

    @staticmethod
    def _strip_empty_collections(game_data: dict[str, Any]) -> dict[str, Any]:
        """Return ``game_data`` without the keys whose value is ``None`` or an empty list or dict.

        ``/data`` returns every collection key, populating only the requested ones: unrequested list
        collections come back as ``[]`` and unrequested single-object collections as ``None``. Falsy
        scalars (``0``, ``False``, ``""``) are kept.
        """
        return {
            key: value
            for key, value in game_data.items()
            if value is not None and (value or not isinstance(value, (list, dict)))
        }

    @staticmethod
    def _build_unit_stats_endpoint(flags: list[str] | None = None, language: str | None = None) -> str:
        """Build the stats endpoint string with query parameters.

        A well-formed ``language`` that is not in ``Constants.LANGUAGES`` logs a warning and is still sent,
        so a language the game adds before the list is updated keeps working.

        Returns:
            Endpoint string like ``"api?flags=calcGP&language=eng_us"``.

        Raises:
            SwgohComlinkValueError: If flags contains invalid values, or language is not a language code
                such as ``eng_us``.
        """
        _allowed_flags = {
            "gameStyle",
            "calcGP",
            "onlyGP",
            "withoutModCalc",
            "percentVals",
            "useMax",
            "scaled",
            "unscaled",
            "statIDs",
            "enums",
            "noSpace",
        }

        query: dict[str, str] = {}
        if flags:
            if isinstance(flags, list) and set(flags).issubset(_allowed_flags):
                query["flags"] = ",".join(flags)
            else:
                raise SwgohComlinkValueError(
                    f'Invalid argument. <flags> should be a list of strings with one or more of "'
                    f"{_allowed_flags} flag values."
                )

        if language:
            if not isinstance(language, str) or not _LANGUAGE_CODE.fullmatch(language):
                raise SwgohComlinkValueError(
                    f"Invalid argument. <language> should be a language code such as 'eng_us', got {language!r}."
                )
            if language.lower() not in Constants.LANGUAGES:
                logger.warning(
                    "Unknown language %r; sending it anyway. Known languages: %s",
                    language,
                    ", ".join(Constants.LANGUAGES),
                )
            query["language"] = language

        return f"api?{urlencode(query, safe=',')}" if query else "api"

    # ── Enums cache ──────────────────────────────────────────────────────

    @property
    def enums_cache(self) -> CachedEnums:
        """The cached ``get_enums()`` response and its game data version, read together in one step.

        Use this rather than reading ``enums`` and ``enums_version`` one after the other when the two
        must belong together, for example when another thread may call ``get_enums()`` meanwhile.
        """
        return self._enums_cache

    @property
    def enums(self) -> dict[str, Any] | None:
        """The last ``get_enums()`` response cached on this client, or None; ``enums_cache.enums``."""
        return self._enums_cache.enums

    @enums.setter
    def enums(self, value: dict[str, Any] | None) -> None:
        self._enums_cache = replace(self._enums_cache, enums=value)

    @property
    def enums_version(self) -> str | None:
        """The game data version ``enums`` was fetched under, or None; ``enums_cache.version``."""
        return self._enums_cache.version

    @enums_version.setter
    def enums_version(self, value: str | None) -> None:
        self._enums_cache = replace(self._enums_cache, version=value)

    @property
    def version(self) -> str:
        return self.__version__

    @version.setter
    def version(self, value: str) -> None:
        raise AttributeError("Module 'version' is read-only")

    @version.deleter
    def version(self) -> None:
        raise AttributeError("Module 'version' is read-only")
