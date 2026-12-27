"""Shared fixtures for running one test body against both the sync and async Comlink clients.

``make_comlink``/``comlink`` are parametrized over :class:`SwgohComlink` and
:class:`SwgohComlinkAsync`; drive the client through the ``call`` fixture, which awaits the
result only when the client is async::

    async def test_something(comlink, call):
        assert await call(comlink, "get_enums") == ...

``run`` does the same for the helpers that take a client, and adds their ``async_`` twins.
Constants and plain functions that several test modules need are in ``support.py``.
"""

from __future__ import annotations

import inspect
import re
from collections.abc import AsyncIterator, Awaitable, Callable
from typing import Any

import pytest

import swgoh_comlink.helpers as helpers
from swgoh_comlink import SwgohComlink, SwgohComlinkAsync
from swgoh_comlink import retry as retry_module
from tests.http_mock import HTTPMock
from tests.unit.support import STATS_URL, URL, Client, close_client

Run = Callable[..., Awaitable[Any]]


@pytest.fixture(params=[SwgohComlink, SwgohComlinkAsync], ids=["sync", "async"])
async def make_comlink(request: pytest.FixtureRequest) -> AsyncIterator[Callable[..., Client]]:
    """Build clients of the parametrized type and close every one of them on teardown."""
    clients: list[Client] = []

    def factory(**kwargs: Any) -> Client:
        client = request.param(**{"url": URL, "stats_url": STATS_URL, **kwargs})
        clients.append(client)
        return client

    yield factory
    for client in clients:
        await close_client(client)


@pytest.fixture
def comlink(make_comlink: Callable[..., Client]) -> Client:
    return make_comlink()


async def _call(client: Client, method: str, /, *args: Any, **kwargs: Any) -> Any:
    result = getattr(client, method)(*args, **kwargs)
    return await result if inspect.isawaitable(result) else result


@pytest.fixture
def call() -> Callable[..., Awaitable[Any]]:
    """``await call(client, "method", **kwargs)`` works for either client type."""
    return _call


@pytest.fixture(params=["sync", "async", "async-twin"])
async def run(request: pytest.FixtureRequest) -> AsyncIterator[Run]:
    """``await run("get_guild_members", **kwargs)`` calls a client-backed helper three ways.

    With the sync client, with the async client passed to the same helper (which must hand back an
    awaitable), and through the helper's explicit ``async_`` twin.
    """
    client = SwgohComlink(url=URL) if request.param == "sync" else SwgohComlinkAsync(url=URL)

    async def invoke(name: str, /, **kwargs: Any) -> Any:
        helper = getattr(helpers, f"async_{name}" if request.param == "async-twin" else name)
        result = helper(client, **kwargs)
        if isinstance(client, SwgohComlinkAsync):
            assert inspect.isawaitable(result), f"{name} must return an awaitable for the async client"
            return await result
        return result

    yield invoke
    await close_client(client)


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
def clock(monkeypatch: pytest.MonkeyPatch) -> dict[str, float]:
    """Controllable monotonic clock for version cache expiry."""
    state = {"t": 1000.0}
    monkeypatch.setattr("swgoh_comlink._base._now", lambda: state["t"])
    return state


@pytest.fixture
def no_era_files(http_mock: HTTPMock) -> None:
    """Answer 404 for the Era and Overcharge files StatCalc fetches after the default gameData.json."""
    files = re.compile(r".*/gamedata/main/(eraDefinition|overcharge\w+|table)\.json$")
    http_mock.add_response(url=files, status_code=404, is_optional=True, is_reusable=True)
