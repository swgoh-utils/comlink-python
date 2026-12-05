"""Health-check endpoints (``/livez``, ``/readyz``) and the deprecated ``get_name_spaces`` on both clients."""

from __future__ import annotations

import warnings
from collections.abc import Awaitable, Callable
from typing import Any

import pytest

from swgoh_comlink import RetryPolicy, SwgohComlink, SwgohComlinkAsync
from swgoh_comlink import retry as retry_module
from swgoh_comlink._http import httpx
from swgoh_comlink.exceptions import (
    SwgohComlinkClientError,
    SwgohComlinkDeprecationWarning,
    SwgohComlinkException,
    SwgohComlinkHTTPError,
    SwgohComlinkUnavailableError,
)
from tests.http_mock import HTTPMock

Client = SwgohComlink | SwgohComlinkAsync
Call = Callable[..., Awaitable[Any]]
MakeClient = Callable[..., Client]

URL = "http://localhost:3000"
OK = {"status": "ok"}
HEALTH_METHODS = [
    pytest.param("get_livez", "livez", id="livez"),
    pytest.param("get_readyz", "readyz", id="readyz"),
]


@pytest.fixture
def waits(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    """Record every sleep the clients ask for instead of sleeping."""
    recorded: list[float] = []

    async def async_sleep(seconds: float) -> None:
        recorded.append(seconds)

    monkeypatch.setattr(retry_module, "_sleep", recorded.append)
    monkeypatch.setattr(retry_module, "_async_sleep", async_sleep)
    monkeypatch.setattr(retry_module, "_clock", lambda: 1000.0)
    monkeypatch.setattr(retry_module, "_random", lambda: 0.0)
    return recorded


# ── Success ──────────────────────────────────────────────────────────────


@pytest.mark.parametrize(("method", "route"), HEALTH_METHODS)
async def test_health_probe_gets_its_route(
    comlink: Client, call: Call, http_mock: HTTPMock, method: str, route: str
) -> None:
    http_mock.add_response(json=OK)

    assert await call(comlink, method) == OK

    request = http_mock.get_request()
    assert request is not None
    assert request.method == "GET"
    assert str(request.url) == f"{URL}/{route}"
    assert request.content == b""


@pytest.mark.parametrize(("method", "route"), HEALTH_METHODS)
async def test_health_probe_signs_the_request_when_hmac_is_set(
    make_comlink: MakeClient, call: Call, http_mock: HTTPMock, method: str, route: str
) -> None:
    http_mock.add_response(json=OK)
    comlink = make_comlink(access_key="public", secret_key="private")

    assert await call(comlink, method) == OK

    request = http_mock.get_request()
    assert request is not None
    assert "x-date" in request.headers
    assert "authorization" in request.headers


@pytest.mark.parametrize("method", [m.values[0] for m in HEALTH_METHODS])
def test_health_probes_have_no_camel_case_alias(method: str) -> None:
    for cls in (SwgohComlink, SwgohComlinkAsync):
        assert hasattr(cls, method)
        assert not hasattr(cls, "".join(part.title() if i else part for i, part in enumerate(method.split("_"))))


# ── Errors ───────────────────────────────────────────────────────────────


@pytest.mark.parametrize(("method", "route"), HEALTH_METHODS)
@pytest.mark.parametrize(
    ("status", "expected"),
    [
        (503, SwgohComlinkUnavailableError),
        (404, SwgohComlinkClientError),
        (500, SwgohComlinkHTTPError),
    ],
)
async def test_health_probe_http_error_is_typed(
    comlink: Client,
    call: Call,
    http_mock: HTTPMock,
    method: str,
    route: str,
    status: int,
    expected: type[SwgohComlinkHTTPError],
) -> None:
    http_mock.add_response(status_code=status, json={"message": "nope"})

    with pytest.raises(expected) as exc_info:
        await call(comlink, method)

    assert type(exc_info.value) is expected


@pytest.mark.parametrize(("method", "route"), HEALTH_METHODS)
async def test_health_probe_transport_error_is_comlink_exception(
    comlink: Client, call: Call, http_mock: HTTPMock, method: str, route: str
) -> None:
    http_mock.add_exception(httpx.ConnectError("refused"))

    with pytest.raises(SwgohComlinkException) as exc_info:
        await call(comlink, method)

    assert not isinstance(exc_info.value, SwgohComlinkHTTPError)


# ── Never retried or paced ───────────────────────────────────────────────


@pytest.mark.parametrize(("method", "route"), HEALTH_METHODS)
async def test_health_probe_503_is_a_single_attempt_with_a_retry_policy(
    make_comlink: MakeClient, call: Call, http_mock: HTTPMock, waits: list[float], method: str, route: str
) -> None:
    http_mock.add_response(status_code=503, json={"code": "UNAVAILABLE", "message": "starting up"})
    http_mock.add_response(json=OK, is_optional=True)  # a retry would reach this one
    comlink = make_comlink(retry=RetryPolicy(attempts=3))

    with pytest.raises(SwgohComlinkUnavailableError):
        await call(comlink, method)

    assert len(http_mock.get_requests()) == 1
    assert waits == []


@pytest.mark.parametrize(("method", "route"), HEALTH_METHODS)
async def test_health_probe_is_not_paced(
    make_comlink: MakeClient, call: Call, http_mock: HTTPMock, waits: list[float], method: str, route: str
) -> None:
    http_mock.add_response(json=OK, is_reusable=True)
    comlink = make_comlink(retry=RetryPolicy(min_interval=0.4))

    for _ in range(3):
        assert await call(comlink, method) == OK

    assert len(http_mock.get_requests()) == 3
    assert waits == []


# ── get_name_spaces deprecation ──────────────────────────────────────────


async def test_get_name_spaces_warns_and_still_works(comlink: Client, call: Call, http_mock: HTTPMock) -> None:
    http_mock.add_response(json={"nameSpaces": []})

    with pytest.warns(SwgohComlinkDeprecationWarning, match="removed from the Comlink service") as record:
        out = await call(comlink, "get_name_spaces", only_compatible=True)

    assert out == {"nameSpaces": []}
    assert "v3" in str(record[0].message)
    assert "no replacement" in str(record[0].message)
    request = http_mock.get_request()
    assert request is not None
    assert str(request.url) == f"{URL}/getNameSpaces"


def test_get_name_spaces_warning_points_at_the_caller_sync(http_mock: HTTPMock) -> None:
    http_mock.add_response(json={})
    client = SwgohComlink(url=URL)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        client.get_name_spaces()  # the warning must name this line's file

    [warning] = [w for w in caught if issubclass(w.category, SwgohComlinkDeprecationWarning)]
    assert warning.filename == __file__
    client.close()


async def test_get_name_spaces_warning_points_at_the_caller_async(http_mock: HTTPMock) -> None:
    http_mock.add_response(json={})

    async with SwgohComlinkAsync(url=URL) as client:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            await client.get_name_spaces()

    [warning] = [w for w in caught if issubclass(w.category, SwgohComlinkDeprecationWarning)]
    assert warning.filename == __file__


async def test_get_name_spaces_404_still_raises_client_error(comlink: Client, call: Call, http_mock: HTTPMock) -> None:
    http_mock.add_response(status_code=404, json={"message": "Route not found"})

    with pytest.warns(SwgohComlinkDeprecationWarning), pytest.raises(SwgohComlinkClientError):
        await call(comlink, "get_name_spaces")
