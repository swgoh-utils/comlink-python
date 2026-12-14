"""Failures to connect are retried when ``RetryPolicy.retry_connect_errors`` is set; later failures never are.

HTTP is mocked with ``http_mock`` and no test sleeps: the ``waits`` fixture records every wait the clients ask for.
"""

from __future__ import annotations

import dataclasses
import logging
from collections.abc import Callable

import pytest

from swgoh_comlink import RetryPolicy
from swgoh_comlink import retry as retry_module
from swgoh_comlink._http import httpx
from swgoh_comlink.exceptions import (
    SwgohComlinkConnectionError,
    SwgohComlinkConnectTimeoutError,
    SwgohComlinkHTTPError,
    SwgohComlinkTimeoutError,
    SwgohComlinkTransportError,
)
from tests.http_mock import HTTPMock
from tests.unit.support import PLAYER_URL, URL, Call, MakeComlink, refused


def _connection_error() -> SwgohComlinkConnectionError:
    return SwgohComlinkConnectionError("refused", method="POST", endpoint="player", url=URL)


# ── The policy ──────────────────────────────────────────────────────────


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


# ── Through the clients ─────────────────────────────────────────────────


@pytest.mark.parametrize(
    "error",
    [refused, lambda: httpx.ConnectTimeout(""), lambda: httpx.PoolTimeout("")],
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


# A policy that spells out retry_connect_errors=False is equal to the default one, so it has no row of its own.
@pytest.mark.parametrize("retry", [None, RetryPolicy()], ids=["no-policy", "default-policy"])
async def test_connection_failures_are_raised_at_once_without_the_flag(
    make_comlink: MakeComlink, call: Call, http_mock: HTTPMock, waits: list[float], retry: RetryPolicy | None
) -> None:
    http_mock.add_exception(refused(), url=PLAYER_URL)

    with pytest.raises(SwgohComlinkConnectionError):
        await call(make_comlink(retry=retry), "get_player", allycode=123456789)

    assert len(http_mock.get_requests(url=PLAYER_URL)) == 1
    assert waits == []


# The clients decide by the class of the error raised, and the mapping tests pin the class of every failure of the
# HTTP package: one row for the timeout class and one for the plain transport class cover both.
@pytest.mark.parametrize(
    "error",
    [lambda: httpx.ReadTimeout("timed out"), lambda: httpx.ReadError("reset")],
    ids=["read-timeout", "read-error"],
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
    http_mock.add_exception(refused(), url=PLAYER_URL)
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
