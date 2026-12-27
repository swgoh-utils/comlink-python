"""Network failures are identifiable: each failure of the HTTP package is raised as a typed transport error.

HTTP is mocked with ``http_mock`` where a library exception has to be injected; the real-socket tests use
throwaway listeners on 127.0.0.1 and never reach a Comlink service.
"""

from __future__ import annotations

import copy
import pickle
import socket
from collections.abc import Callable, Iterator

import pytest

import swgoh_comlink
from swgoh_comlink._http import httpx
from swgoh_comlink.exceptions import (
    SwgohComlinkConnectionError,
    SwgohComlinkConnectTimeoutError,
    SwgohComlinkException,
    SwgohComlinkHTTPError,
    SwgohComlinkTimeoutError,
    SwgohComlinkTransportError,
)
from tests.http_mock import HTTPMock
from tests.unit.support import PLAYER_URL, STATS_URL, URL, Call, MakeComlink, refused

TRANSPORT_CLASSES = (
    SwgohComlinkTransportError,
    SwgohComlinkConnectionError,
    SwgohComlinkTimeoutError,
    SwgohComlinkConnectTimeoutError,
)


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


# ── The exception classes ───────────────────────────────────────────────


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


# ── Mapping the HTTP package's errors ───────────────────────────────────


# Every row also shows that a handler for the library's base exception still catches a transport error.
@pytest.mark.parametrize(
    ("error", "expected", "kind"),
    [
        pytest.param(refused, SwgohComlinkConnectionError, "connection refused", id="refused"),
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
    http_mock.add_exception(refused())
    comlink = make_comlink(url=url, access_key="pubkey", secret_key="privkey")

    with pytest.raises(SwgohComlinkConnectionError) as info:
        await call(comlink, "get_player", allycode=123456789)

    assert info.value.url == shown
    text = f"{info.value}{info.value!r}"
    for secret in ("hunter2", "user:", "pubkey", "privkey", "Authorization", "allyCode", "123456789"):
        assert secret not in text


# ── Real sockets: the HTTP package's own exceptions, not injected ones ──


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
