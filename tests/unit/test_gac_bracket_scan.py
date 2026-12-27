"""Request behaviour of the Grand Arena bracket scan: counts, no repeated requests, concurrency, league warning."""

from __future__ import annotations

import asyncio
import logging
from collections import Counter
from typing import Any

import pytest

from swgoh_comlink.helpers import async_get_gac_brackets, get_gac_brackets
from swgoh_comlink.helpers._gac import _DEFAULT_BATCH_SIZE, _SLOW_START_MAX_WIDTH, _fetch_window

_EVENT = {"gameEvent": [{"id": "EVT", "type": 10, "instance": [{"id": "INST"}]}]}
_PREFIX = "EVT:INST:"
_COUNTS = [0, 1, 2, 3, 5, 1023, 1024, 1025, 2047, 2048, 2049, 3000]


def _players(index: int) -> list[dict[str, str]]:
    return [{"name": f"P{index}"}]


def _group(kwargs: dict[str, Any]) -> tuple[str, int]:
    """The (league, index) a leaderboard request names, after checking the rest of its arguments."""
    assert kwargs["leaderboard_type"] == 4
    assert kwargs["event_instance_id"] == "EVT:INST"
    prefix, league, index = kwargs["group_id"].rsplit(":", 2)
    assert prefix + ":" == _PREFIX
    return league, int(index)


class FakeSync:
    __comlink_type__ = "SwgohComlink"

    def __init__(self, count: int) -> None:
        self.count = count
        self.requests: list[tuple[str, int]] = []

    def get_events(self) -> dict[str, Any]:
        return _EVENT

    def get_gac_leaderboard(self, **kwargs: Any) -> dict[str, Any]:
        league, index = _group(kwargs)
        self.requests.append((league, index))
        return {"player": _players(index) if index < self.count else []}


class FakeAsync:
    __comlink_type__ = "SwgohComlinkAsync"

    def __init__(self, count: int) -> None:
        self.count = count
        self.requests: list[tuple[str, int]] = []
        self.in_flight = 0
        self.max_in_flight = 0

    async def get_events(self) -> dict[str, Any]:
        return _EVENT

    async def get_gac_leaderboard(self, **kwargs: Any) -> dict[str, Any]:
        league, index = _group(kwargs)
        self.requests.append((league, index))
        self.in_flight += 1
        self.max_in_flight = max(self.max_in_flight, self.in_flight)
        try:
            await asyncio.sleep(0)
            return {"player": _players(index) if index < self.count else []}
        finally:
            self.in_flight -= 1


def _scan_fn(fn: Any) -> Any:
    """The helper typed loosely: the fakes stand in for the real clients, which the overloads require."""
    return fn


def _reference(count: int, limit: int) -> dict[int, Any]:
    """Fetch 0, 1, 2, ... until empty or ``limit`` is reached."""
    stop = count if limit <= 0 else min(count, limit)
    return {index: _players(index) for index in range(stop)}


async def _scan(kind: str, count: int, limit: int, league: str = "kyber") -> tuple[dict[int, Any], list[int]]:
    client: FakeSync | FakeAsync
    if kind == "sync":
        client = FakeSync(count)
        result = _scan_fn(get_gac_brackets)(client, league, limit)
    else:
        client = FakeAsync(count)
        scan = _scan_fn(get_gac_brackets if kind == "dual" else async_get_gac_brackets)
        result = await scan(client, league, limit)
    assert {name for name, _ in client.requests} <= {league}
    return result, [index for _, index in client.requests]


# "dual" is the sync name given an async client. It hands straight over to the async scan, so it runs the same code
# as "async": the tables below use the two real kinds and add one "dual" row each to show the call is forwarded.
KINDS = ["sync", "async"]

_FULL_SCANS = [
    *(pytest.param(kind, count, id=f"{kind}-{count}") for kind in KINDS for count in _COUNTS),
    pytest.param("dual", 5, id="dual-5"),
]


@pytest.mark.parametrize(("kind", "count"), _FULL_SCANS)
async def test_full_scan_requests_each_bracket_once_and_matches_reference(kind: str, count: int):
    result, requested = await _scan(kind, count, 0)

    assert result == _reference(count, 0)
    assert list(result) == sorted(result)
    assert [i for i, n in Counter(requested).items() if n > 1] == []


# The limited async scan requests bracket 0, then phases 1 | 2-3 | 4-7 | 8-15 | ..., so where the league ends and where
# the limit cuts a phase short both matter: every count is crossed with every limit. The limit 50 stands for any
# limit inside the phase 32-63; the full window's size plays no part in a limited scan.
_ASYNC_LIMITED = [
    pytest.param("async", count, limit, id=f"async-count{count}-limit{limit}")
    for count in (0, 1, 2, 5, 60, 1025)
    for limit in (1, 2, 5, 50, 120, 5000)
]
# The limited sync scan is one loop from bracket 0 that stops at the limit or at the first empty bracket, so only how
# the count compares with the limit matters: one row on each side of every boundary.
_SYNC_LIMITED = [
    pytest.param("sync", 0, 1, id="sync-empty-limit1"),
    pytest.param("sync", 0, 5, id="sync-empty-limit5"),
    pytest.param("sync", 1, 1, id="sync-count1-limit1"),
    pytest.param("sync", 2, 1, id="sync-count2-limit1"),
    pytest.param("sync", 1, 2, id="sync-count1-limit2"),
    pytest.param("sync", 2, 2, id="sync-count2-limit2"),
    pytest.param("sync", 2, 5, id="sync-count2-limit5"),
    pytest.param("sync", 5, 5, id="sync-count5-limit5"),
    pytest.param("sync", 60, 50, id="sync-count60-limit50"),
    pytest.param("sync", 60, 120, id="sync-count60-limit120"),
    pytest.param("sync", 1025, 120, id="sync-count1025-limit120"),
    pytest.param("sync", 1025, 5000, id="sync-count1025-limit5000"),
]


@pytest.mark.parametrize(
    ("kind", "count", "limit"),
    [*_ASYNC_LIMITED, *_SYNC_LIMITED, pytest.param("dual", 1025, 120, id="dual-count1025-limit120")],
)
async def test_limited_scan_matches_reference_without_repeats(kind: str, count: int, limit: int):
    result, requested = await _scan(kind, count, limit)

    assert result == _reference(count, limit)
    assert list(result) == sorted(result)
    assert all(index < limit for index in requested)
    assert [i for i, n in Counter(requested).items() if n > 1] == []


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("limit", [1, 3, 10, 200])
async def test_limit_n_costs_exactly_n_bracket_requests(kind: str, limit: int):
    result, requested = await _scan(kind, 3000, limit)

    assert len(result) == limit
    # Every bracket is non-empty, so no request is spent proving emptiness: brackets 0 to limit - 1 and nothing else.
    assert sorted(requested) == list(range(limit))


async def test_sync_limit_stops_at_the_first_empty_bracket():
    result, requested = await _scan("sync", 4, 100)

    assert list(result) == [0, 1, 2, 3]
    assert requested == [0, 1, 2, 3, 4]  # the one request that proves the league has no more brackets


async def test_async_limit_above_count_stops_starting_requests_after_an_empty_one():
    result, requested = await _scan("async", 4, 100_000)

    assert list(result) == [0, 1, 2, 3]
    assert len(requested) <= 4 + 1 + _SLOW_START_MAX_WIDTH


@pytest.mark.parametrize("kind", KINDS)
async def test_empty_league_costs_one_bracket_request(kind: str):
    for limit in (0, 1, 7):
        result, requested = await _scan(kind, 0, limit)
        assert result == {}
        assert requested == [0]


async def test_full_scan_only_requests_beyond_the_last_bracket_while_searching():
    _, requested = await _scan("sync", 3000, 0)

    assert sorted(requested)[:3000] == list(range(3000))
    assert len([index for index in requested if index >= 3000]) <= 12


# ── Async concurrency ────────────────────────────────────────────────────


class GatedAsync:
    """Async client whose requests for chosen indices wait for an event, so ordering is structural."""

    __comlink_type__ = "SwgohComlinkAsync"

    def __init__(self, count: int, gated: set[int] | None = None) -> None:
        self.count = count
        self.gates = {index: asyncio.Event() for index in gated or ()}
        self.started: list[int] = []
        self.in_flight = 0
        self.max_in_flight = 0

    async def get_events(self) -> dict[str, Any]:
        return _EVENT

    async def get_gac_leaderboard(self, **kwargs: Any) -> dict[str, Any]:
        _, index = _group(kwargs)
        self.started.append(index)
        self.in_flight += 1
        self.max_in_flight = max(self.max_in_flight, self.in_flight)
        try:
            await asyncio.sleep(0)
            if index in self.gates:
                await self.gates[index].wait()
            return {"player": _players(index) if index < self.count else []}
        finally:
            self.in_flight -= 1


async def _until(predicate: Any) -> None:
    for _ in range(10_000):
        if predicate():
            return
        await asyncio.sleep(0)
    raise AssertionError("condition never became true")


async def test_async_full_scan_runs_the_full_window():
    client = GatedAsync(3000)

    result = await async_get_gac_brackets(client, "kyber", 0)

    assert len(result) == 3000
    assert client.max_in_flight == _DEFAULT_BATCH_SIZE


async def test_async_limited_scan_stays_within_its_slow_start_width():
    client = GatedAsync(2000)

    result = await async_get_gac_brackets(client, "kyber", 1500)

    assert len(result) == 1500
    assert 1 < client.max_in_flight <= _SLOW_START_MAX_WIDTH
    assert client.max_in_flight <= _DEFAULT_BATCH_SIZE


async def test_async_limited_window_slides_past_a_slow_request():
    # Indices 32..63 form one phase, run 8 wide. Bracket 33 never answers, yet later ones in the phase still start.
    client = GatedAsync(500, gated={33})
    task = asyncio.ensure_future(async_get_gac_brackets(client, "kyber", 300))

    await _until(lambda: 63 in client.started)

    assert not task.done()
    assert client.in_flight <= 8
    assert 33 in client.started
    assert sum(1 for index in client.started if index > 33) >= 30
    client.gates[33].set()
    result = await task
    assert list(result) == list(range(300))
    assert sorted(client.started) == list(range(300))


async def test_async_full_scan_fetch_phase_is_windowed_too():
    client = GatedAsync(3000, gated={5})
    task = asyncio.ensure_future(async_get_gac_brackets(client, "kyber"))

    await _until(lambda: 5 in client.started and len(client.started) > 600)

    assert not task.done()
    client.gates[5].set()
    assert list(await task) == list(range(3000))
    assert client.max_in_flight == _DEFAULT_BATCH_SIZE
    assert [i for i, n in Counter(client.started).items() if n > 1] == []


@pytest.mark.parametrize(
    ("count", "max_requests"),
    [(1, 13), (2, 14), (3, 15), (5, 17), (101, 113), (5000, 5017)],
)
async def test_async_limit_far_above_count_wastes_no_more_than_the_old_scan(count: int, max_requests: int):
    """The old scan cost about count + 12 to 17 (a boundary search, then every bracket again)."""
    result, requested = await _scan("async", count, 10_000)

    assert list(result) == list(range(count))
    assert len(requested) <= max_requests
    assert len([index for index in requested if index >= count]) <= _SLOW_START_MAX_WIDTH
    assert [i for i, n in Counter(requested).items() if n > 1] == []


async def test_fetch_window_closes_cleanly_while_suspended():
    gate = asyncio.Event()

    async def fetch(index: int) -> list[Any]:
        await gate.wait()
        return [index]

    before = asyncio.all_tasks()
    coroutine = _fetch_window(fetch, range(5))
    coroutine.send(None)  # runs to the point where it waits for its workers

    coroutine.close()  # must not raise "coroutine ignored GeneratorExit"

    leftover = asyncio.all_tasks() - before
    assert len(leftover) == 5, "the window was closed before it had started a worker for each index"
    for task in leftover:
        task.cancel()
    await asyncio.gather(*leftover, return_exceptions=True)


# ── Async failure ────────────────────────────────────────────────────────


class Boom(Exception):
    pass


class FailingAsync(GatedAsync):
    async def get_gac_leaderboard(self, **kwargs: Any) -> dict[str, Any]:
        _, index = _group(kwargs)
        if index == 7:
            await asyncio.sleep(0)
            raise Boom("bracket 7")
        return await super().get_gac_leaderboard(**kwargs)


@pytest.mark.parametrize("limit", [0, 300])
async def test_async_failure_propagates_and_leaves_no_tasks(limit: int):
    before = asyncio.all_tasks()
    client = FailingAsync(500, gated=set(range(10, 200)))

    with pytest.raises(Boom, match="bracket 7"):
        await async_get_gac_brackets(client, "kyber", limit)

    assert asyncio.all_tasks() - before == set()
    assert client.in_flight == 0


# ── League warning ───────────────────────────────────────────────────────


@pytest.mark.parametrize("kind", KINDS)
async def test_unknown_league_logs_one_warning_and_is_sent_unchanged(kind: str, caplog: pytest.LogCaptureFixture):
    with caplog.at_level(logging.WARNING, logger="swgoh_comlink.helpers._gac"):
        result, _ = await _scan(kind, 0, 0, league="Kyberr")

    assert result == {}
    warnings = [r for r in caplog.records if r.levelno == logging.WARNING]
    assert len(warnings) == 1
    message = warnings[0].getMessage()
    assert "Kyberr" in message
    assert "not a known league" in message
    assert all(name in message for name in ("kyber", "aurodium", "chromium", "bronzium", "carbonite"))
    assert "empty result" in message


# Both scans compare the name through one shared check, so every spelling runs on one kind and one on the other.
@pytest.mark.parametrize(
    ("kind", "league"),
    [
        pytest.param("sync", "kyber", id="sync-kyber"),
        pytest.param("sync", "KYBER", id="sync-KYBER"),
        pytest.param("sync", "Kyber", id="sync-Kyber"),
        pytest.param("async", "KYBER", id="async-KYBER"),
    ],
)
async def test_known_league_spellings_do_not_warn_and_are_sent_unchanged(
    kind: str, league: str, caplog: pytest.LogCaptureFixture
):
    with caplog.at_level(logging.WARNING, logger="swgoh_comlink.helpers._gac"):
        result, _ = await _scan(kind, 3, 0, league=league)  # _scan asserts every request names `league` as given

    assert list(result) == [0, 1, 2]
    assert [r for r in caplog.records if r.levelno >= logging.WARNING] == []
