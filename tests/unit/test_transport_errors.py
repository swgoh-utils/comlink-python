"""Network failures are identifiable and controllable: typed transport errors, timeouts, URL checks, retries.

HTTP is mocked with ``http_mock`` where a library exception has to be injected; the real-socket tests use
throwaway listeners on 127.0.0.1 and never reach a Comlink service.
"""

from __future__ import annotations

import copy
import dataclasses
import inspect
import ipaddress
import logging
import pickle
import socket
import sys
from collections.abc import Awaitable, Callable, Iterator
from typing import Any

import httpx as legacy_httpx
import httpx2
import pytest

import swgoh_comlink
from swgoh_comlink import RetryPolicy, SwgohComlink, SwgohComlinkAsync, _http
from swgoh_comlink import retry as retry_module
from swgoh_comlink._base import DEFAULT_TIMEOUT, GAME_DATA_TIMEOUT
from swgoh_comlink._http import httpx
from swgoh_comlink.exceptions import (
    SwgohComlinkConnectionError,
    SwgohComlinkConnectTimeoutError,
    SwgohComlinkException,
    SwgohComlinkHTTPError,
    SwgohComlinkTimeoutError,
    SwgohComlinkTransportError,
    SwgohComlinkTypeError,
    SwgohComlinkValueError,
)
from tests.http_mock import HTTPMock

Client = SwgohComlink | SwgohComlinkAsync
Call = Callable[..., Awaitable[Any]]
MakeComlink = Callable[..., Client]

URL = "http://localhost:3000"
STATS_URL = "http://localhost:3223"
PLAYER_URL = f"{URL}/player"
TRANSPORT_CLASSES = (
    SwgohComlinkTransportError,
    SwgohComlinkConnectionError,
    SwgohComlinkTimeoutError,
    SwgohComlinkConnectTimeoutError,
)


@pytest.fixture
def waits(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    """Record every sleep the clients ask for instead of sleeping, on a frozen clock and without jitter."""
    recorded: list[float] = []

    async def async_sleep(seconds: float) -> None:
        recorded.append(seconds)

    monkeypatch.setattr(retry_module, "_sleep", recorded.append)
    monkeypatch.setattr(retry_module, "_async_sleep", async_sleep)
    monkeypatch.setattr(retry_module, "_clock", lambda: 1000.0)
    monkeypatch.setattr(retry_module, "_random", lambda: 0.0)
    return recorded


@pytest.fixture
def closed_port() -> int:
    """A port on 127.0.0.1 with nothing listening, so a connection to it is refused."""
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@pytest.fixture
def silent_port() -> Iterator[int]:
    """A port on 127.0.0.1 that accepts connections (in the kernel backlog) and never answers."""
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        sock.listen(8)
        yield sock.getsockname()[1]


def _refused() -> httpx.ConnectError:
    """The HTTP package's error for a refused connection, with the OS error behind it."""
    error = httpx.ConnectError("[Errno 61] Connection refused")
    error.__cause__ = ConnectionRefusedError(61, "Connection refused")
    return error


def _connection_error() -> SwgohComlinkConnectionError:
    return SwgohComlinkConnectionError("refused", method="POST", endpoint="player", url=URL)


# ── Part 1: exception classes and mapping ───────────────────────────────


def test_hierarchy() -> None:
    assert issubclass(SwgohComlinkTransportError, SwgohComlinkException)
    assert issubclass(SwgohComlinkConnectionError, SwgohComlinkTransportError)
    assert issubclass(SwgohComlinkTimeoutError, SwgohComlinkTransportError)
    assert issubclass(SwgohComlinkConnectTimeoutError, SwgohComlinkConnectionError)
    assert issubclass(SwgohComlinkConnectTimeoutError, SwgohComlinkTimeoutError)
    assert not issubclass(SwgohComlinkTransportError, SwgohComlinkHTTPError)


@pytest.mark.parametrize("cls", TRANSPORT_CLASSES)
def test_exported_from_the_package(cls: type[SwgohComlinkTransportError]) -> None:
    assert getattr(swgoh_comlink, cls.__name__) is cls
    assert cls.__name__ in swgoh_comlink.__all__
    assert cls.__name__ in swgoh_comlink.exceptions.__all__


@pytest.mark.parametrize("cls", TRANSPORT_CLASSES)
def test_pickle_and_copy_keep_type_message_and_attributes(cls: type[SwgohComlinkTransportError]) -> None:
    error = cls("POST /player to http://h:1 failed: x", method="POST", endpoint="player", url="http://h:1")
    for clone in (pickle.loads(pickle.dumps(error)), copy.copy(error), copy.deepcopy(error)):
        assert type(clone) is cls
        assert str(clone) == str(error)
        assert (clone.method, clone.endpoint, clone.url) == ("POST", "player", "http://h:1")
    assert repr(error) == f"{cls.__name__}(method='POST', endpoint='player', url='http://h:1')"


@pytest.mark.parametrize(
    ("error", "expected", "kind"),
    [
        pytest.param(_refused, SwgohComlinkConnectionError, "connection refused", id="refused"),
        pytest.param(
            lambda: httpx.ConnectError("[Errno 8] nodename nor servname provided, or not known"),
            SwgohComlinkConnectionError,
            "could not connect",
            id="connect-error-without-os-error",
        ),
        pytest.param(lambda: httpx.ConnectTimeout(""), SwgohComlinkConnectTimeoutError, "timed out connecting"),
        pytest.param(
            lambda: httpx.PoolTimeout(""),
            SwgohComlinkConnectTimeoutError,
            "timed out waiting for a free connection in the pool",
        ),
        pytest.param(
            lambda: httpx.ReadTimeout("timed out"), SwgohComlinkTimeoutError, "timed out waiting for the response"
        ),
        pytest.param(
            lambda: httpx.WriteTimeout("timed out"), SwgohComlinkTimeoutError, "timed out sending the request"
        ),
        pytest.param(lambda: httpx.TimeoutException("slow"), SwgohComlinkTimeoutError, "timed out"),
        pytest.param(
            lambda: httpx.ReadError(""), SwgohComlinkTransportError, "connection broke while reading the response"
        ),
        pytest.param(
            lambda: httpx.WriteError("broken pipe"),
            SwgohComlinkTransportError,
            "connection broke while sending the request",
        ),
        pytest.param(
            lambda: httpx.RemoteProtocolError("Server disconnected without sending a response."),
            SwgohComlinkTransportError,
            "the server broke the HTTP protocol",
        ),
        pytest.param(
            lambda: httpx.LocalProtocolError("bad header"),
            SwgohComlinkTransportError,
            "the request could not be sent over HTTP",
        ),
        pytest.param(
            lambda: httpx.UnsupportedProtocol("Request URL has an unsupported protocol 'ftp://'."),
            SwgohComlinkTransportError,
            "unsupported URL scheme",
        ),
        pytest.param(lambda: httpx.ProxyError("no proxy"), SwgohComlinkTransportError, "proxy error"),
        pytest.param(
            lambda: httpx.TooManyRedirects("Exceeded maximum allowed redirects."),
            SwgohComlinkTransportError,
            "too many redirects",
        ),
        pytest.param(
            lambda: httpx.DecodingError("bad gzip"),
            SwgohComlinkTransportError,
            "the response body could not be decoded",
        ),
        pytest.param(lambda: httpx.NetworkError("odd"), SwgohComlinkTransportError, "request failed"),
    ],
)
async def test_each_library_error_maps_to_its_class_and_message(
    make_comlink: MakeComlink,
    call: Call,
    http_mock: HTTPMock,
    error: Callable[[], httpx.RequestError],
    expected: type[SwgohComlinkTransportError],
    kind: str,
) -> None:
    original = error()
    http_mock.add_exception(original, url=PLAYER_URL)

    with pytest.raises(SwgohComlinkTransportError) as info:
        await call(make_comlink(), "get_player", allycode=123456789)

    raised = info.value
    assert type(raised) is expected
    detail = str(original)
    assert str(raised) == f"POST /player to {URL} failed: {kind}" + (f" ({detail})" if detail else "")
    assert (raised.method, raised.endpoint, raised.url) == ("POST", "player", URL)
    assert raised.__cause__ is original
    assert isinstance(raised, SwgohComlinkException)


async def test_unresolvable_host_is_named(make_comlink: MakeComlink, call: Call, http_mock: HTTPMock) -> None:
    error = httpx.ConnectError("[Errno 8] nodename nor servname provided, or not known")
    error.__cause__ = socket.gaierror(8, "nodename nor servname provided, or not known")
    http_mock.add_exception(error)

    with pytest.raises(SwgohComlinkConnectionError, match="failed: host name could not be resolved \\(\\[Errno 8\\]"):
        await call(make_comlink(), "get_player", allycode=123456789)


async def test_get_request_is_named(make_comlink: MakeComlink, call: Call, http_mock: HTTPMock) -> None:
    http_mock.add_exception(httpx.ConnectTimeout(""), url=f"{URL}/livez", method="GET")

    with pytest.raises(SwgohComlinkConnectTimeoutError) as info:
        await call(make_comlink(), "get_livez")

    assert (info.value.method, info.value.endpoint, info.value.url) == ("GET", "livez", URL)
    assert str(info.value) == f"GET /livez to {URL} failed: timed out connecting"


async def test_stats_endpoint_is_named_with_its_query(
    make_comlink: MakeComlink, call: Call, http_mock: HTTPMock
) -> None:
    http_mock.add_exception(httpx.ConnectTimeout(""), url=f"{STATS_URL}/api?flags=calcGP", method="POST")

    with pytest.raises(SwgohComlinkConnectTimeoutError) as info:
        await call(make_comlink(), "get_unit_stats", request_payload=[{}], flags=["calcGP"])

    assert (info.value.method, info.value.endpoint, info.value.url) == ("POST", "api?flags=calcGP", STATS_URL)
    assert str(info.value) == f"POST /api?flags=calcGP to {STATS_URL} failed: timed out connecting"


@pytest.mark.parametrize(
    ("url", "shown"),
    [
        pytest.param("http://user:hunter2@localhost:3000", URL, id="url-as-given"),
        # The client fills in the https port and keeps the credentials, so they are there to leak.
        pytest.param("https://user:hunter2@localhost", "https://localhost:443", id="port-filled-in"),
    ],
)
async def test_message_never_carries_credentials(
    make_comlink: MakeComlink, call: Call, http_mock: HTTPMock, url: str, shown: str
) -> None:
    http_mock.add_exception(_refused())
    comlink = make_comlink(url=url, access_key="pubkey", secret_key="privkey")

    with pytest.raises(SwgohComlinkConnectionError) as info:
        await call(comlink, "get_player", allycode=123456789)

    assert info.value.url == shown
    text = f"{info.value}{info.value!r}"
    for secret in ("hunter2", "user:", "pubkey", "privkey", "Authorization", "allyCode", "123456789"):
        assert secret not in text


async def test_existing_handlers_still_catch_transport_errors(
    make_comlink: MakeComlink, call: Call, http_mock: HTTPMock
) -> None:
    http_mock.add_exception(httpx.ReadTimeout("timed out"))

    with pytest.raises(SwgohComlinkException):
        await call(make_comlink(), "get_player", allycode=123456789)


# Real sockets: the HTTP package's own exceptions, not injected ones.


async def test_refused_port_raises_connection_error(make_comlink: MakeComlink, call: Call, closed_port: int) -> None:
    url = f"http://127.0.0.1:{closed_port}"

    with pytest.raises(SwgohComlinkConnectionError) as info:
        await call(make_comlink(url=url), "get_player", allycode=123456789)

    assert type(info.value) is SwgohComlinkConnectionError
    assert str(info.value).startswith(f"POST /player to {url} failed: connection refused (")
    # The HTTP package's own wording differs between the sync and async network backends; it is kept verbatim.
    assert str(info.value).endswith(f"({info.value.__cause__})")
    assert isinstance(info.value.__cause__, httpx.ConnectError)


async def test_silent_listener_raises_timeout_not_connection_error(
    make_comlink: MakeComlink, call: Call, silent_port: int
) -> None:
    url = f"http://127.0.0.1:{silent_port}"

    with pytest.raises(SwgohComlinkTimeoutError) as info:
        await call(make_comlink(url=url, timeout=0.2), "get_player", allycode=123456789)

    assert not isinstance(info.value, SwgohComlinkConnectionError)
    assert str(info.value).startswith(f"POST /player to {url} failed: timed out waiting for the response")
    assert isinstance(info.value.__cause__, httpx.ReadTimeout)


# ── Part 2: timeouts ─────────────────────────────────────────────────────


def _request_timeout(http_mock: HTTPMock, url: str) -> dict[str, float | None]:
    request = http_mock.get_request(url=url)
    assert request is not None
    return request.extensions["timeout"]


async def test_timeouts_default_to_todays_values(make_comlink: MakeComlink, call: Call, http_mock: HTTPMock) -> None:
    http_mock.add_response(url=PLAYER_URL, json={})
    http_mock.add_response(url=f"{URL}/data", json={})
    http_mock.add_response(url=f"{STATS_URL}/api", json=[])
    comlink = make_comlink()

    await call(comlink, "get_player", allycode=123456789)
    await call(comlink, "get_game_data", version="v", items=1)
    await call(comlink, "get_unit_stats", request_payload=[{}])

    assert (comlink.timeout, comlink.game_data_timeout) == (None, None)
    assert comlink.client.timeout == comlink.stats_client.timeout == httpx.Timeout(DEFAULT_TIMEOUT)
    assert _request_timeout(http_mock, PLAYER_URL) == httpx.Timeout(120.0).as_dict()
    assert _request_timeout(http_mock, f"{STATS_URL}/api") == httpx.Timeout(120.0).as_dict()
    assert _request_timeout(http_mock, f"{URL}/data") == httpx.Timeout(GAME_DATA_TIMEOUT).as_dict()
    assert GAME_DATA_TIMEOUT == 300.0


async def test_timeouts_are_passed_through(make_comlink: MakeComlink, call: Call, http_mock: HTTPMock) -> None:
    http_mock.add_response(url=PLAYER_URL, json={})
    http_mock.add_response(url=f"{URL}/data", json={})
    http_mock.add_response(url=f"{STATS_URL}/api", json=[])
    data_timeout = httpx.Timeout(600.0, connect=2.0)
    comlink = make_comlink(timeout=7.5, game_data_timeout=data_timeout)

    await call(comlink, "get_player", allycode=123456789)
    await call(comlink, "get_game_data", version="v", items=1)
    await call(comlink, "get_unit_stats", request_payload=[{}])

    assert (comlink.timeout, comlink.game_data_timeout) == (7.5, data_timeout)
    assert _request_timeout(http_mock, PLAYER_URL) == httpx.Timeout(7.5).as_dict()
    assert _request_timeout(http_mock, f"{STATS_URL}/api") == httpx.Timeout(7.5).as_dict()
    assert _request_timeout(http_mock, f"{URL}/data") == data_timeout.as_dict()


async def test_each_timeout_leaves_the_other_alone(make_comlink: MakeComlink, call: Call, http_mock: HTTPMock) -> None:
    http_mock.add_response(url=PLAYER_URL, json={})
    http_mock.add_response(url=f"{URL}/data", json={})
    split = httpx.Timeout(60.0, connect=1.0)
    comlink = make_comlink(timeout=split)

    await call(comlink, "get_player", allycode=123456789)
    await call(comlink, "get_game_data", version="v", items=1)

    assert comlink.client.timeout == comlink.stats_client.timeout == split
    assert _request_timeout(http_mock, PLAYER_URL) == split.as_dict()
    assert _request_timeout(http_mock, f"{URL}/data") == httpx.Timeout(GAME_DATA_TIMEOUT).as_dict()


@pytest.mark.parametrize("name", ["timeout", "game_data_timeout"])
@pytest.mark.parametrize("bad", [True, "5", [5], object()])
def test_timeout_type_is_checked(make_comlink: MakeComlink, name: str, bad: object) -> None:
    with pytest.raises(SwgohComlinkTypeError, match=f"^{name} must be a number"):
        make_comlink(**{name: bad})


@pytest.mark.parametrize("name", ["timeout", "game_data_timeout"])
@pytest.mark.parametrize(
    "bad",
    [0, 0.0, -1, float("nan"), float("inf"), float("-inf"), 10**400, -(10**400), int(sys.float_info.max) + 1],
    ids=["0", "0.0", "-1", "nan", "inf", "-inf", "huge-int", "huge-negative-int", "int-past-float-max"],
)
def test_timeout_value_is_checked(make_comlink: MakeComlink, name: str, bad: float) -> None:
    with pytest.raises(SwgohComlinkValueError, match=f"^{name} must be a finite, positive number"):
        make_comlink(**{name: bad})


@pytest.mark.parametrize("value", [1, 0.25, 120.0])
def test_positive_numbers_are_accepted(make_comlink: MakeComlink, value: float) -> None:
    comlink = make_comlink(timeout=value, game_data_timeout=value)
    assert comlink.timeout == comlink.game_data_timeout == value
    assert comlink.client.timeout == httpx.Timeout(value)


def test_largest_int_a_float_can_hold_is_accepted(make_comlink: MakeComlink) -> None:
    """An int is accepted while it is no larger than the largest float; past that it is rejected (see above)."""
    largest = int(sys.float_info.max)
    comlink = make_comlink(timeout=largest, game_data_timeout=largest)
    assert comlink.timeout == comlink.game_data_timeout == largest


# The Timeout class of the HTTP package that is NOT active, so this holds on either backend.
OTHER_TIMEOUT: type[Any] = legacy_httpx.Timeout if _http.BACKEND == "httpx2" else httpx2.Timeout


@pytest.mark.parametrize("name", ["timeout", "game_data_timeout"])
def test_other_packages_timeout_is_rejected_by_name(make_comlink: MakeComlink, name: str) -> None:
    other = OTHER_TIMEOUT(5.0)
    with pytest.raises(SwgohComlinkTypeError) as info:
        make_comlink(**{name: other})
    other_name = f"{type(other).__module__.partition('.')[0]}.Timeout"
    assert str(info.value) == (
        f"{name} must be a number, None or an instance of {httpx.__name__}.Timeout, got {other_name}."
    )
    assert other_name != f"{httpx.__name__}.Timeout"


def test_no_timeout_object_is_passed_through(make_comlink: MakeComlink) -> None:
    unlimited = httpx.Timeout(None)
    comlink = make_comlink(timeout=unlimited, game_data_timeout=unlimited)
    assert comlink.timeout is comlink.game_data_timeout is unlimited
    assert comlink.client.timeout == unlimited


@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
def test_docstring_says_a_timeout_object_is_passed_through(cls: type[Client]) -> None:
    doc = " ".join((inspect.getdoc(cls) or "").split())
    assert "a ``Timeout`` is passed through as given, unchecked" in doc


# ── Part 3: URL handling ─────────────────────────────────────────────────

# Every combination below constructed before URL checking was added, and gave these exact base URLs.
UNCHANGED_URLS: list[tuple[dict[str, Any], str, str]] = [
    ({"url": "http://localhost:3000"}, "http://localhost:3000", "http://localhost:3223"),
    ({"url": "http://localhost:3000", "port": 4000}, "http://localhost:4000", "http://localhost:3223"),
    ({"url": "http://localhost:3000/"}, "http://localhost:3000", "http://localhost:3223"),
    ({"url": "http://localhost:3000/", "port": 4000}, "http://localhost:4000", "http://localhost:3223"),
    ({"url": "http://localhost:3000//"}, "http://localhost:3000", "http://localhost:3223"),
    ({"url": "http://localhost:3000//", "port": 4000}, "http://localhost:4000", "http://localhost:3223"),
    ({"url": "http://localhost"}, "http://localhost", "http://localhost:3223"),
    ({"url": "http://localhost", "port": 4000}, "http://localhost:4000", "http://localhost:3223"),
    ({"url": "http://localhost/"}, "http://localhost", "http://localhost:3223"),
    ({"url": "http://localhost/", "port": 4000}, "http://localhost:4000", "http://localhost:3223"),
    ({"url": "http://example.com"}, "http://example.com", "http://localhost:3223"),
    ({"url": "http://example.com", "port": 4000}, "http://example.com:4000", "http://localhost:3223"),
    ({"url": "http://example.com/"}, "http://example.com", "http://localhost:3223"),
    ({"url": "http://example.com/", "port": 4000}, "http://example.com:4000", "http://localhost:3223"),
    ({"url": "http://example.com/comlink"}, "http://example.com/comlink", "http://localhost:3223"),
    ({"url": "http://example.com/comlink", "port": 4000}, "http://example.com:4000/comlink", "http://localhost:3223"),
    ({"url": "http://example.com/comlink/"}, "http://example.com/comlink", "http://localhost:3223"),
    ({"url": "http://example.com/comlink/", "port": 4000}, "http://example.com:4000/comlink", "http://localhost:3223"),
    ({"url": "http://example.com:8080/comlink/"}, "http://example.com:8080/comlink", "http://localhost:3223"),
    (
        {"url": "http://example.com:8080/comlink/", "port": 4000},
        "http://example.com:4000/comlink",
        "http://localhost:3223",
    ),
    ({"url": "https://example.com"}, "https://example.com:443", "http://localhost:3223"),
    ({"url": "https://example.com", "port": 4000}, "https://example.com:4000", "http://localhost:3223"),
    ({"url": "https://example.com/"}, "https://example.com:443", "http://localhost:3223"),
    ({"url": "https://example.com/", "port": 4000}, "https://example.com:4000", "http://localhost:3223"),
    ({"url": "https://example.com:8443"}, "https://example.com:8443", "http://localhost:3223"),
    ({"url": "https://example.com:8443", "port": 4000}, "https://example.com:4000", "http://localhost:3223"),
    ({"url": "https://example.com:8443/"}, "https://example.com:8443", "http://localhost:3223"),
    ({"url": "https://example.com:8443/", "port": 4000}, "https://example.com:4000", "http://localhost:3223"),
    ({"url": "https://example.com/comlink"}, "https://example.com:443/comlink", "http://localhost:3223"),
    ({"url": "https://example.com/comlink", "port": 4000}, "https://example.com:4000/comlink", "http://localhost:3223"),
    ({"url": "https://example.com/comlink/"}, "https://example.com:443/comlink", "http://localhost:3223"),
    (
        {"url": "https://example.com/comlink/", "port": 4000},
        "https://example.com:4000/comlink",
        "http://localhost:3223",
    ),
    ({"url": "https://EXAMPLE.com"}, "https://example.com:443", "http://localhost:3223"),
    ({"url": "https://EXAMPLE.com", "port": 4000}, "https://example.com:4000", "http://localhost:3223"),
    ({"url": "https://example.com:443"}, "https://example.com:443", "http://localhost:3223"),
    ({"url": "https://example.com:443", "port": 4000}, "https://example.com:4000", "http://localhost:3223"),
    ({"url": "HTTP://EXAMPLE.COM:3000"}, "HTTP://EXAMPLE.COM:3000", "http://localhost:3223"),
    ({"url": "HTTP://EXAMPLE.COM:3000", "port": 4000}, "http://example.com:4000", "http://localhost:3223"),
    ({"url": "HTTP://example.com"}, "HTTP://example.com", "http://localhost:3223"),
    ({"url": "HTTP://example.com", "port": 4000}, "http://example.com:4000", "http://localhost:3223"),
    ({"url": "HTTPS://example.com"}, "HTTPS://example.com", "http://localhost:3223"),
    ({"url": "HTTPS://example.com", "port": 4000}, "https://example.com:4000", "http://localhost:3223"),
    ({"url": "HTTPS://example.com:8443"}, "HTTPS://example.com:8443", "http://localhost:3223"),
    ({"url": "HTTPS://example.com:8443", "port": 4000}, "https://example.com:4000", "http://localhost:3223"),
    ({"url": "Https://example.com"}, "Https://example.com", "http://localhost:3223"),
    ({"url": "Https://example.com", "port": 4000}, "https://example.com:4000", "http://localhost:3223"),
    ({"url": "http://127.0.0.1:3000"}, "http://127.0.0.1:3000", "http://localhost:3223"),
    ({"url": "http://127.0.0.1:3000", "port": 4000}, "http://127.0.0.1:4000", "http://localhost:3223"),
    ({"url": "http://[::1]:3000"}, "http://[::1]:3000", "http://localhost:3223"),
    ({"url": "http://[::1]:3000/"}, "http://[::1]:3000", "http://localhost:3223"),
    ({"url": "https://[::1]:8443"}, "https://[::1]:8443", "http://localhost:3223"),
    ({"url": "http://[::1]"}, "http://[::1]", "http://localhost:3223"),
    ({"url": "http://user:pw@example.com:3000"}, "http://user:pw@example.com:3000", "http://localhost:3223"),
    (
        {"url": "http://user:pw@example.com:3000", "port": 4000},
        "http://user:pw@example.com:4000",
        "http://localhost:3223",
    ),
    ({"url": "https://user:pw@example.com"}, "https://user:pw@example.com:443", "http://localhost:3223"),
    ({"url": "https://user:pw@example.com", "port": 4000}, "https://user:pw@example.com:4000", "http://localhost:3223"),
    ({"url": "https://user:pw@example.com:8443"}, "https://user:pw@example.com:8443", "http://localhost:3223"),
    (
        {"url": "https://user:pw@example.com:8443", "port": 4000},
        "https://user:pw@example.com:4000",
        "http://localhost:3223",
    ),
    ({"url": "http://example.com?x=1"}, "http://example.com?x=1", "http://localhost:3223"),
    ({"url": "http://example.com?x=1", "port": 4000}, "http://example.com:4000?x=1", "http://localhost:3223"),
    ({"url": "http://example.com/#frag"}, "http://example.com/#frag", "http://localhost:3223"),
    ({"url": "http://example.com/#frag", "port": 4000}, "http://example.com:4000/#frag", "http://localhost:3223"),
    ({"url": "  http://example.com", "port": 4000}, "http://example.com:4000", "http://localhost:3223"),
    ({"url": "http://example.com:3000/a/b/"}, "http://example.com:3000/a/b", "http://localhost:3223"),
    ({"url": "http://example.com:3000/a/b/", "port": 4000}, "http://example.com:4000/a/b", "http://localhost:3223"),
    ({"stats_url": "http://localhost:3223"}, "http://localhost:3000", "http://localhost:3223"),
    ({"stats_url": "http://localhost:3223", "stats_port": 4001}, "http://localhost:3000", "http://localhost:4001"),
    # stats_url is not checked, so values that construct today keep constructing.
    ({"stats_url": "localhost:3223"}, "http://localhost:3000", "localhost:3223"),
    ({"stats_url": "localhost:3223", "stats_port": 4001}, "http://localhost:3000", "localhost://None:4001/3223"),
    ({"stats_url": ""}, "http://localhost:3000", ""),
    ({"stats_url": "", "stats_port": 4001}, "http://localhost:3000", "//None:4001"),
    ({"stats_url": "ftp://x"}, "http://localhost:3000", "ftp://x"),
    ({"stats_url": "ftp://x", "stats_port": 4001}, "http://localhost:3000", "ftp://x:4001"),
    ({"stats_url": "https://stats.example.com"}, "http://localhost:3000", "https://stats.example.com:443"),
    (
        {"stats_url": "https://user:pw@stats.example.com"},
        "http://localhost:3000",
        "https://user:pw@stats.example.com:443",
    ),
    (
        {"stats_url": "http://user:pw@stats.example.com:3223", "stats_port": 4001},
        "http://localhost:3000",
        "http://user:pw@stats.example.com:4001",
    ),
    # An "@" in the password stays part of the password, and an IPv6 host keeps its brackets.
    ({"url": "https://user:p%40w@[::1]"}, "https://user:p%40w@[::1]:443", "http://localhost:3223"),
    ({"url": "https://user@example.com"}, "https://user@example.com:443", "http://localhost:3223"),
    (
        {"stats_url": "https://stats.example.com", "stats_port": 4001},
        "http://localhost:3000",
        "https://stats.example.com:4001",
    ),
    ({"stats_url": "http://[::1]:3223"}, "http://localhost:3000", "http://[::1]:3223"),
    ({"stats_url": "HTTPS://stats.example.com/"}, "http://localhost:3000", "HTTPS://stats.example.com"),
    (
        {"stats_url": "HTTPS://stats.example.com/", "stats_port": 4001},
        "http://localhost:3000",
        "https://stats.example.com:4001",
    ),
    ({"host": "example.com"}, "http://example.com:3000", "http://example.com:3223"),
    ({"host": "example.com", "stats_port": 4001}, "http://example.com:3000", "http://example.com:4001"),
    ({"host": "example.com", "port": 4000}, "http://example.com:4000", "http://example.com:3223"),
    ({"host": "example.com", "port": 4000, "stats_port": 4001}, "http://example.com:4000", "http://example.com:4001"),
    ({"host": "127.0.0.1"}, "http://127.0.0.1:3000", "http://127.0.0.1:3223"),
    ({"host": "127.0.0.1", "stats_port": 4001}, "http://127.0.0.1:3000", "http://127.0.0.1:4001"),
    ({"host": "127.0.0.1", "port": 4000}, "http://127.0.0.1:4000", "http://127.0.0.1:3223"),
    ({"host": "127.0.0.1", "port": 4000, "stats_port": 4001}, "http://127.0.0.1:4000", "http://127.0.0.1:4001"),
    ({"host": "[::1]"}, "http://[::1]:3000", "http://[::1]:3223"),
    ({"host": "[::1]", "stats_port": 4001}, "http://[::1]:3000", "http://[::1]:4001"),
    ({"host": "[::1]", "port": 4000}, "http://[::1]:4000", "http://[::1]:3223"),
    ({"host": "[::1]", "port": 4000, "stats_port": 4001}, "http://[::1]:4000", "http://[::1]:4001"),
    ({"host": "EXAMPLE.com"}, "http://EXAMPLE.com:3000", "http://EXAMPLE.com:3223"),
    ({"host": "EXAMPLE.com", "stats_port": 4001}, "http://EXAMPLE.com:3000", "http://EXAMPLE.com:4001"),
    ({"host": "EXAMPLE.com", "port": 4000}, "http://EXAMPLE.com:4000", "http://EXAMPLE.com:3223"),
    ({"host": "EXAMPLE.com", "port": 4000, "stats_port": 4001}, "http://EXAMPLE.com:4000", "http://EXAMPLE.com:4001"),
    # host replaces url outright, so an unusable url is ignored rather than rejected.
    ({"host": "example.com", "url": "nonsense"}, "http://example.com:3000", "http://example.com:3223"),
]


def _bare(cls: type[Client], **kwargs: Any) -> Client:
    """A client built without the test defaults, so the constructor's own defaults apply."""
    return cls(**kwargs)


@pytest.mark.parametrize(("kwargs", "url_base", "stats_url_base"), UNCHANGED_URLS)
@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
def test_url_bases_are_unchanged(cls: type[Client], kwargs: dict[str, Any], url_base: str, stats_url_base: str) -> None:
    client = _bare(cls, **kwargs)
    assert (client.url_base, client.stats_url_base) == (url_base, stats_url_base)
    if isinstance(client, SwgohComlink):
        client.close()


@pytest.mark.parametrize(
    ("kwargs", "url_base", "stats_url_base"),
    [
        ({"host": "::1"}, "http://[::1]:3000", "http://[::1]:3223"),
        ({"host": "::1", "port": 4000, "stats_port": 4001}, "http://[::1]:4000", "http://[::1]:4001"),
        ({"host": "fe80::1"}, "http://[fe80::1]:3000", "http://[fe80::1]:3223"),
        ({"host": "2001:db8::5", "port": 4000}, "http://[2001:db8::5]:4000", "http://[2001:db8::5]:3223"),
        ({"url": "http://[::1]:3000", "port": 4000}, "http://[::1]:4000", "http://localhost:3223"),
        ({"url": "https://[::1]:8443/", "port": 4000}, "https://[::1]:4000", "http://localhost:3223"),
        ({"url": "https://[::1]"}, "https://[::1]:443", "http://localhost:3223"),
        ({"stats_url": "http://[::1]:3223", "stats_port": 4001}, "http://localhost:3000", "http://[::1]:4001"),
        ({"stats_url": "https://[::1]"}, "http://localhost:3000", "https://[::1]:443"),
    ],
)
@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
def test_ipv6_urls_are_bracketed(cls: type[Client], kwargs: dict[str, Any], url_base: str, stats_url_base: str) -> None:
    client = _bare(cls, **kwargs)
    assert (client.url_base, client.stats_url_base) == (url_base, stats_url_base)
    if isinstance(client, SwgohComlink):
        client.close()


async def test_ipv6_host_reaches_the_bracketed_url(make_comlink: MakeComlink, call: Call, http_mock: HTTPMock) -> None:
    http_mock.add_response(url="http://[::1]:3000/player", json={"name": "p"})
    assert await call(make_comlink(host="::1"), "get_player", allycode=123456789) == {"name": "p"}


@pytest.mark.parametrize(
    ("url", "suggestion"),
    [
        ("localhost:3000", "http://localhost:3000"),
        ("example.com", "http://example.com"),
        ("localhost", "http://localhost"),
    ],
)
@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
def test_url_without_scheme_is_rejected_with_a_suggestion(cls: type[Client], url: str, suggestion: str) -> None:
    with pytest.raises(SwgohComlinkValueError) as info:
        _bare(cls, url=url)
    message = str(info.value)
    assert repr(url) in message
    assert message.endswith(f" If the scheme is missing, pass '{suggestion}'.")


@pytest.mark.parametrize("url", ["ftp://example.com", "http://", "http:///path", "", "/path", "  http://example.com"])
@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
def test_url_without_http_scheme_or_host_is_rejected(cls: type[Client], url: str) -> None:
    with pytest.raises(SwgohComlinkValueError, match="^url must be an http or https URL with a host") as info:
        _bare(cls, url=url)
    assert repr(url) in str(info.value)
    assert "If the scheme is missing" not in str(info.value)


@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
def test_url_with_port_but_no_scheme_is_rejected(cls: type[Client]) -> None:
    with pytest.raises(SwgohComlinkValueError, match="'localhost:3000'"):
        _bare(cls, url="localhost:3000", port=4000)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"url": "http://example.com:abc"},
        {"stats_url": "http://stats.example.com:abc"},
        {"host": "example.com:3000"},
        {"url": "http://[::1"},
    ],
)
@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
def test_invalid_url_raises_value_error(cls: type[Client], kwargs: dict[str, Any]) -> None:
    with pytest.raises(SwgohComlinkValueError, match="is not a valid URL") as info:
        _bare(cls, **kwargs)
    assert isinstance(info.value.__cause__, httpx.InvalidURL)


@pytest.mark.parametrize(
    ("host", "url_base", "stats_url_base"),
    [
        (ipaddress.IPv4Address("127.0.0.1"), "http://127.0.0.1:3000", "http://127.0.0.1:3223"),
        (ipaddress.IPv6Address("::1"), "http://[::1]:3000", "http://[::1]:3223"),
        (ipaddress.ip_address("fe80::1"), "http://[fe80::1]:3000", "http://[fe80::1]:3223"),
        (123, "http://123:3000", "http://123:3223"),
    ],
    ids=["ipv4-address", "ipv6-address", "ipv6-ip-address", "int"],
)
@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
def test_non_string_host_is_formatted(cls: type[Client], host: object, url_base: str, stats_url_base: str) -> None:
    client = _bare(cls, host=host)
    assert (client.url_base, client.stats_url_base) == (url_base, stats_url_base)
    if isinstance(client, SwgohComlink):
        client.close()


@pytest.mark.parametrize(
    "kwargs",
    [
        {"url": "user:s3cret@h:3000"},
        {"url": "user:s3cret@h:3000", "port": 4000},
        {"url": "ftp://user:s3cret@h"},
        {"url": "http://user:s3cret@h:abc"},
        {"stats_url": "http://user:s3cret@stats:abc"},
        {"url": "  user@h"},
        # A password holding an unencoded "/", "?" or "#" does not parse as credentials.
        {"url": "http://user:s3/cret@h:3000"},
        {"url": "http://user:s3?cret@h:3000"},
        {"url": "http://user:s3#cret@h:3000"},
        {"stats_url": "http://user:s3/cret@stats:3223"},
        {"url": "user:s3/cret@h:3000"},
        {"url": "ftp://user:s3/cret@h"},
        {"host": "http://user:s3cret@h\x00"},
        # On https the default port is filled in first, and the standard library rejects these itself.
        {"url": "https://user:s3/cret@h"},
        {"url": "https://user:s3?cret@h"},
        {"url": "https://user:s3#cret@h"},
        {"url": "https://user:s3//cret@h"},
        {"stats_url": "https://user:s3/cret@stats"},
    ],
)
@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
def test_url_errors_never_show_credentials(cls: type[Client], kwargs: dict[str, Any]) -> None:
    with pytest.raises(SwgohComlinkValueError) as info:
        _bare(cls, **kwargs)
    chain = [info.value, info.value.__cause__, info.value.__context__ if not info.value.__suppress_context__ else None]
    for exc in filter(None, chain):
        for text in (str(exc), repr(exc), repr(exc.args)):
            assert "s3cret" not in text
            assert "cret" not in text
            assert "s3" not in text
            assert "user" not in text


def test_url_error_keeps_the_rest_of_the_value() -> None:
    with pytest.raises(SwgohComlinkValueError) as info:
        SwgohComlink(url="user:s3cret@h:3000")
    assert str(info.value).endswith("got 'h:3000'. If the scheme is missing, pass 'http://h:3000'.")


def test_invalid_url_error_keeps_the_library_detail_when_no_credentials_are_at_risk() -> None:
    with pytest.raises(SwgohComlinkValueError) as info:
        SwgohComlink(url="http://user:s3cret@h:abc")
    assert str(info.value) == "url 'http://h:abc' is not a valid URL: Invalid port: 'abc'"
    assert info.value.__cause__ is not None


def test_invalid_url_error_drops_the_library_detail_when_it_could_quote_a_password() -> None:
    with pytest.raises(SwgohComlinkValueError) as info:
        SwgohComlink(url="http://user:s3/cret@h:3000")
    assert str(info.value) == "url 'http://h:3000' is not a valid URL"
    assert info.value.__cause__ is None


@pytest.mark.parametrize("value", ["localhost/path@x", "h:3000/a@b", "localhost?x=a@b"])
def test_url_error_gives_no_suggestion_when_the_shown_value_may_be_cut_short(value: str) -> None:
    # Everything up to the last "@" is hidden, so what is left may not be the host: suggest nothing.
    with pytest.raises(SwgohComlinkValueError) as info:
        SwgohComlink(url=value)
    assert "If the scheme is missing" not in str(info.value)


def test_url_error_still_suggests_the_scheme_for_a_plain_host() -> None:
    with pytest.raises(SwgohComlinkValueError) as info:
        SwgohComlink(url="localhost:3000")
    assert str(info.value).endswith("If the scheme is missing, pass 'http://localhost:3000'.")


@pytest.mark.parametrize(
    "kwargs",
    [
        {"url": "http://[::1", "port": 3000},
        {"stats_url": "http://user:s3cret@[::1", "stats_port": 5},
    ],
)
def test_a_port_override_on_an_unreadable_url_raises_the_library_error(kwargs: dict[str, Any]) -> None:
    with pytest.raises(SwgohComlinkValueError, match="is not a valid URL") as info:
        SwgohComlink(**kwargs)
    assert "s3cret" not in str(info.value)
    assert info.value.__cause__ is None


def test_plain_http_warning_does_not_log_credentials(caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.WARNING, logger="swgoh_comlink._base"):
        client = SwgohComlink(
            url="http://user:s3cret@service.test:3000",
            stats_url="http://other:pa55word@service.test:3223",
            access_key="public",
            secret_key="private",
        )
    client.close()
    (record,) = [r for r in caplog.records if "plain HTTP" in r.getMessage()]
    message = record.getMessage()
    assert "http://service.test:3000 and http://service.test:3223" in message
    for secret in ("s3cret", "pa55word", "user", "other"):
        assert secret not in message
    # The client still sends the credentials it was given.
    assert client.url_base == "http://user:s3cret@service.test:3000"


# ── Part 4: retrying failures to connect ────────────────────────────────


def test_retry_connect_errors_is_the_last_field_and_off_by_default() -> None:
    assert dataclasses.fields(RetryPolicy)[-1].name == "retry_connect_errors"
    assert RetryPolicy().retry_connect_errors is False
    positional = RetryPolicy(3, (1.0,), False, 10.0, False, False, 0.5, frozenset({"player"}), 0.0)
    assert positional.retry_connect_errors is False
    assert positional.jitter == 0.0


def test_retry_delay_for_connection_errors() -> None:
    error = _connection_error()
    assert RetryPolicy().retry_delay(error, attempt=1) is None
    policy = RetryPolicy(retry_connect_errors=True, backoff=(1.0, 2.0))
    assert [policy.retry_delay(error, attempt=n) for n in range(1, 6)] == [1.0, 2.0, 2.0, 2.0, None]
    assert RetryPolicy(retry_connect_errors=True, backoff=()).retry_delay(error, attempt=1) == 0.0
    assert RetryPolicy(retry_connect_errors=True, attempts=1).retry_delay(error, attempt=1) is None
    timeout = SwgohComlinkConnectTimeoutError("t", method="POST", endpoint="player", url=URL)
    assert policy.retry_delay(timeout, attempt=1) == 1.0


@pytest.mark.parametrize("cls", [SwgohComlinkTransportError, SwgohComlinkTimeoutError])
def test_retry_delay_never_retries_a_failure_after_sending(cls: type[SwgohComlinkTransportError]) -> None:
    error = cls("x", method="POST", endpoint="player", url=URL)
    assert RetryPolicy(retry_connect_errors=True).retry_delay(error, attempt=1) is None


def test_retry_delay_for_http_errors_is_unchanged() -> None:
    rate = SwgohComlinkHTTPError.from_response(httpx.Response(429))
    unavailable = SwgohComlinkHTTPError.from_response(httpx.Response(503, headers={"Retry-After": "2"}))
    server = SwgohComlinkHTTPError.from_response(httpx.Response(500))
    for policy in (RetryPolicy(), RetryPolicy(retry_connect_errors=True)):
        assert policy.retry_delay(rate, attempt=1) == 5.0
        assert policy.retry_delay(rate, attempt=9) is None
        assert policy.retry_delay(unavailable, attempt=1) == 2.0
        assert policy.retry_delay(server, attempt=1) is None


@pytest.mark.parametrize(
    "error",
    [_refused, lambda: httpx.ConnectTimeout(""), lambda: httpx.PoolTimeout("")],
    ids=["refused", "connect-timeout", "pool-timeout"],
)
async def test_connection_failures_are_retried_when_enabled(
    make_comlink: MakeComlink,
    call: Call,
    http_mock: HTTPMock,
    waits: list[float],
    error: Callable[[], httpx.RequestError],
) -> None:
    http_mock.add_exception(error(), url=PLAYER_URL)
    http_mock.add_exception(error(), url=PLAYER_URL)
    http_mock.add_response(url=PLAYER_URL, json={"name": "p"})
    comlink = make_comlink(retry=RetryPolicy(retry_connect_errors=True, attempts=3, backoff=(1.0, 2.0)))

    assert await call(comlink, "get_player", allycode=123456789) == {"name": "p"}
    assert len(http_mock.get_requests(url=PLAYER_URL)) == 3
    assert waits == [1.0, 2.0]


async def test_connection_retries_stop_at_the_attempt_limit(
    make_comlink: MakeComlink, call: Call, http_mock: HTTPMock, waits: list[float]
) -> None:
    http_mock.add_exception(httpx.ConnectError("refused"), url=PLAYER_URL, is_reusable=True)
    comlink = make_comlink(retry=RetryPolicy(retry_connect_errors=True, attempts=4, backoff=(1.0,)))

    with pytest.raises(SwgohComlinkConnectionError):
        await call(comlink, "get_player", allycode=123456789)

    assert len(http_mock.get_requests(url=PLAYER_URL)) == 4
    assert waits == [1.0, 1.0, 1.0]


@pytest.mark.parametrize("retry", [None, RetryPolicy(), RetryPolicy(retry_connect_errors=False)])
async def test_connection_failures_are_raised_at_once_without_the_flag(
    make_comlink: MakeComlink, call: Call, http_mock: HTTPMock, waits: list[float], retry: RetryPolicy | None
) -> None:
    http_mock.add_exception(_refused(), url=PLAYER_URL)

    with pytest.raises(SwgohComlinkConnectionError):
        await call(make_comlink(retry=retry), "get_player", allycode=123456789)

    assert len(http_mock.get_requests(url=PLAYER_URL)) == 1
    assert waits == []


@pytest.mark.parametrize(
    "error",
    [
        lambda: httpx.ReadTimeout("timed out"),
        lambda: httpx.WriteTimeout("timed out"),
        lambda: httpx.ReadError("reset"),
        lambda: httpx.RemoteProtocolError("Server disconnected without sending a response."),
    ],
    ids=["read-timeout", "write-timeout", "read-error", "protocol-error"],
)
async def test_failures_after_sending_are_never_retried(
    make_comlink: MakeComlink,
    call: Call,
    http_mock: HTTPMock,
    waits: list[float],
    error: Callable[[], httpx.RequestError],
) -> None:
    http_mock.add_exception(error(), url=PLAYER_URL)
    comlink = make_comlink(retry=RetryPolicy(retry_connect_errors=True))

    with pytest.raises(SwgohComlinkTransportError) as info:
        await call(comlink, "get_player", allycode=123456789)

    assert not isinstance(info.value, SwgohComlinkConnectionError)
    assert len(http_mock.get_requests(url=PLAYER_URL)) == 1
    assert waits == []


async def test_connection_retry_places_no_endpoint_hold(
    make_comlink: MakeComlink, call: Call, http_mock: HTTPMock, waits: list[float]
) -> None:
    http_mock.add_exception(_refused(), url=PLAYER_URL)
    http_mock.add_response(url=PLAYER_URL, json={})
    comlink = make_comlink(retry=RetryPolicy(retry_connect_errors=True, backoff=(3.0,), min_interval=0.5))

    await call(comlink, "get_player", allycode=123456789)

    assert comlink._pacer is not None
    assert comlink._pacer._held == {}
    # The failed caller waits out the backoff itself, on top of the pacing interval.
    assert waits == [3.5]


async def test_connection_retry_applies_jitter_and_logs(
    make_comlink: MakeComlink,
    call: Call,
    http_mock: HTTPMock,
    waits: list[float],
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    monkeypatch.setattr(retry_module, "_random", lambda: 1.0)
    http_mock.add_exception(httpx.ConnectTimeout(""), url=PLAYER_URL)
    http_mock.add_response(url=PLAYER_URL, json={})
    comlink = make_comlink(retry=RetryPolicy(retry_connect_errors=True, attempts=3, backoff=(2.0,), jitter=0.5))

    with caplog.at_level(logging.INFO, logger="swgoh_comlink"):
        await call(comlink, "get_player", allycode=123456789)

    assert waits == [3.0]
    assert "SwgohComlinkConnectTimeoutError on player (attempt 1 of 3); retrying in 2.0s" in caplog.messages


# ── Part 5: closing ──────────────────────────────────────────────────────


def _close_name(client: Client) -> str:
    return "aclose" if isinstance(client, SwgohComlinkAsync) else "close"


async def _run_close(client: Client) -> None:
    if isinstance(client, SwgohComlinkAsync):
        await client.aclose()
    else:
        client.close()


@pytest.mark.parametrize("stats_fails", [False, True])
@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
async def test_close_closes_the_stats_client_when_the_main_close_fails(
    monkeypatch: pytest.MonkeyPatch, cls: type[Client], stats_fails: bool
) -> None:
    client = _bare(cls)
    name = _close_name(client)
    real_main = getattr(client.client, name)
    real_stats = getattr(client.stats_client, name)
    calls: list[str] = []

    async def failing_main() -> None:
        raise RuntimeError("main close failed")

    async def stats() -> None:
        calls.append("stats")
        result = real_stats()
        if result is not None:
            await result
        if stats_fails:
            raise RuntimeError("stats close failed")

    def sync_main() -> None:
        raise RuntimeError("main close failed")

    def sync_stats() -> None:
        calls.append("stats")
        real_stats()
        if stats_fails:
            raise RuntimeError("stats close failed")

    is_async = isinstance(client, SwgohComlinkAsync)
    monkeypatch.setattr(client.client, name, failing_main if is_async else sync_main)
    monkeypatch.setattr(client.stats_client, name, stats if is_async else sync_stats)

    with pytest.raises(RuntimeError, match="^main close failed$"):
        await _run_close(client)

    assert calls == ["stats"]
    assert client.stats_client.is_closed
    result = real_main()
    if result is not None:
        await result


@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
async def test_close_still_closes_both_clients(cls: type[Client]) -> None:
    client = _bare(cls)
    await _run_close(client)
    assert client.client.is_closed
    assert client.stats_client.is_closed
