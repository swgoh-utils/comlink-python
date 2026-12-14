"""Closing a client closes both of its HTTP clients, even when closing the first one fails."""

from __future__ import annotations

import pytest

from swgoh_comlink import SwgohComlink, SwgohComlinkAsync
from tests.unit.support import Client, close_client


def _close_name(client: Client) -> str:
    return "aclose" if isinstance(client, SwgohComlinkAsync) else "close"


@pytest.mark.parametrize("stats_fails", [False, True])
@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
async def test_close_closes_the_stats_client_when_the_main_close_fails(
    monkeypatch: pytest.MonkeyPatch, cls: type[Client], stats_fails: bool
) -> None:
    client = cls()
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
        await close_client(client)

    assert calls == ["stats"]
    assert client.stats_client.is_closed
    result = real_main()
    if result is not None:
        await result


@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
async def test_close_still_closes_both_clients(cls: type[Client]) -> None:
    client = cls()
    await close_client(client)
    assert client.client.is_closed
    assert client.stats_client.is_closed
