"""Where StatCalcAsync does its work: its own worker threads, never the event loop thread.

Most tests here are structural rather than timed: they record which thread ran a calculation, and how
many calculations ran at once, by wrapping a calculator method.
"""

from __future__ import annotations

import asyncio
import contextvars
import copy
import gc
import json
import os
import pickle
import subprocess
import sys
import textwrap
import threading
import time
import warnings
from collections.abc import Callable
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock

import pytest

from swgoh_comlink import _base, wire
from swgoh_comlink.exceptions import SwgohComlinkDeprecationWarning, SwgohComlinkTypeError, SwgohComlinkValueError
from swgoh_comlink.StatCalc import calculator, calculator_async
from swgoh_comlink.StatCalc.calculator_async import StatCalcAsync
from swgoh_comlink.StatCalc.data_builder import builder_async
from tests.http_mock import HTTPMock

_RESOURCES = Path(__file__).resolve().parent.parent / "resources"
_PLAYER_FILE = _RESOURCES / "example-player.json"
_TIMEOUT = 30
_PREFIX = calculator_async._THREAD_NAME_PREFIX
_GIL_ENABLED = getattr(sys, "_is_gil_enabled", lambda: True)()


@pytest.fixture(scope="module")
def player() -> dict[str, Any]:
    """The 386-unit fixture player. Do not mutate; deep-copy it first."""
    return json.loads(_PLAYER_FILE.read_text())


@pytest.fixture(scope="module")
def unit(player: dict[str, Any], game_data: dict[str, Any]) -> dict[str, Any]:
    """A character from the fixture player. Do not mutate; deep-copy it first."""
    return next(
        u for u in player["rosterUnit"] if game_data["unitData"][u["definitionId"].split(":")[0]]["combatType"] == 1
    )


@pytest.fixture
async def calc(game_data: dict[str, Any]) -> Any:
    calc = StatCalcAsync(game_data=game_data)
    yield calc
    await calc.aclose()


class _Recorder:
    """Wraps a calculator method to record the threads it ran on and how many runs overlapped."""

    def __init__(self, method: Callable[..., Any], hold: float = 0.0) -> None:
        self._method = method
        self._hold = hold
        self._lock = threading.Lock()
        self._running = 0
        self.max_running = 0
        self.threads: list[threading.Thread] = []

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        with self._lock:
            self._running += 1
            self.max_running = max(self.max_running, self._running)
            self.threads.append(threading.current_thread())
        try:
            if self._hold:
                # Sleeping releases the GIL, so with more than one worker the runs would overlap.
                time.sleep(self._hold)
            return self._method(*args, **kwargs)
        finally:
            with self._lock:
                self._running -= 1


def _record(monkeypatch: pytest.MonkeyPatch, calc: StatCalcAsync, name: str, hold: float = 0.0) -> _Recorder:
    recorder = _Recorder(getattr(calc, name), hold)
    monkeypatch.setattr(calc, name, recorder)
    return recorder


def _doubled(value: Any) -> Any:
    """Return a copy of *value* with every number in it doubled."""
    if isinstance(value, dict):
        return {key: _doubled(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_doubled(item) for item in value]
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return value
    return value * 2


def _players(player: dict[str, Any], count: int) -> list[dict[str, Any]]:
    return [copy.deepcopy(player) for _ in range(count)]


# ── where and how many at once ───────────────────────────────────────────


@pytest.mark.parametrize(
    ("method", "call"),
    [
        ("calc_char_stats", lambda calc, unit, player: calc.acalc_char_stats(copy.deepcopy(unit))),
        ("calc_roster_stats", lambda calc, unit, player: calc.acalc_roster_stats(copy.deepcopy(player["rosterUnit"]))),
        ("calc_player_stats", lambda calc, unit, player: calc.acalc_player_stats(copy.deepcopy(player))),
        ("calc_roster_stats", lambda calc, unit, player: calc.acalc_player_stats(_players(player, 2))),
    ],
    ids=["char", "roster", "player", "player-list"],
)
async def test_acalc_runs_on_the_calculators_named_threads(
    monkeypatch: pytest.MonkeyPatch,
    calc: StatCalcAsync,
    unit: dict[str, Any],
    player: dict[str, Any],
    method: str,
    call: Callable[..., Any],
) -> None:
    recorder = _record(monkeypatch, calc, method)

    await call(calc, unit, player)

    assert recorder.threads
    assert all(thread.name.startswith(f"{_PREFIX}_") for thread in recorder.threads)
    assert threading.current_thread() not in recorder.threads


async def test_acalc_ship_stats_runs_on_the_calculators_threads(
    monkeypatch: pytest.MonkeyPatch, calc: StatCalcAsync
) -> None:
    def ship_stats(unit: dict[str, Any], crew: list[dict[str, Any]]) -> dict[str, Any]:
        return unit

    recorder = _Recorder(ship_stats)
    monkeypatch.setattr(calc, "calc_ship_stats", recorder)

    assert await calc.acalc_ship_stats({"defId": "X"}, []) == {"defId": "X"}
    assert [thread.name.startswith(f"{_PREFIX}_") for thread in recorder.threads] == [True]


@pytest.mark.skipif(not _GIL_ENABLED, reason="the default runs several workers on a free-threaded build")
async def test_by_default_gathered_calls_run_one_at_a_time_with_the_gil(
    monkeypatch: pytest.MonkeyPatch, calc: StatCalcAsync, unit: dict[str, Any]
) -> None:
    recorder = _record(monkeypatch, calc, "calc_char_stats", hold=0.005)

    await asyncio.gather(*(calc.acalc_char_stats(copy.deepcopy(unit)) for _ in range(8)))

    assert len(recorder.threads) == 8
    assert recorder.max_running == 1


async def test_an_explicit_max_workers_runs_that_many_at_once(game_data: dict[str, Any], unit: dict[str, Any]) -> None:
    # Each call waits until three are running, so this only finishes if three workers exist.
    barrier = threading.Barrier(3, timeout=_TIMEOUT)
    async with await StatCalcAsync.create(game_data=game_data, max_workers=3) as calc:
        original = calc.calc_char_stats

        def wait_for_the_others(*args: Any) -> dict[str, Any]:
            barrier.wait()
            return original(*args)

        calc.__dict__["calc_char_stats"] = wait_for_the_others
        results = await asyncio.gather(*(calc.acalc_char_stats(copy.deepcopy(unit)) for _ in range(3)))

    assert all("stats" in result for result in results)


async def test_the_recorder_sees_overlap_when_there_are_several_workers(
    monkeypatch: pytest.MonkeyPatch, game_data: dict[str, Any], unit: dict[str, Any]
) -> None:
    """Shows the one-at-a-time test above would notice concurrent runs."""
    async with StatCalcAsync(game_data=game_data, max_workers=4) as calc:
        recorder = _record(monkeypatch, calc, "calc_char_stats", hold=0.05)
        await asyncio.gather(*(calc.acalc_char_stats(copy.deepcopy(unit)) for _ in range(4)))

    assert recorder.max_running > 1


@pytest.mark.parametrize(("gil", "cpus", "expected"), [(True, 16, 1), (False, 4, 4), (False, 64, 8), (False, None, 1)])
def test_default_worker_count(monkeypatch: pytest.MonkeyPatch, gil: bool, cpus: int | None, expected: int) -> None:
    monkeypatch.setattr(sys, "_is_gil_enabled", lambda: gil, raising=False)
    monkeypatch.setattr(os, "process_cpu_count", lambda: cpus, raising=False)
    monkeypatch.setattr(os, "cpu_count", lambda: cpus)

    assert calculator_async._default_max_workers() == expected


def test_an_interpreter_without_is_gil_enabled_counts_as_having_the_gil(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delattr(sys, "_is_gil_enabled", raising=False)
    monkeypatch.setattr(os, "cpu_count", lambda: 16)

    assert calculator_async._default_max_workers() == 1


@pytest.mark.parametrize(
    ("max_workers", "error"),
    [
        (True, SwgohComlinkTypeError),
        ("2", SwgohComlinkTypeError),
        (2.0, SwgohComlinkTypeError),
        (0, SwgohComlinkValueError),
        (-1, SwgohComlinkValueError),
    ],
)
async def test_max_workers_is_validated(
    monkeypatch: pytest.MonkeyPatch, game_data: dict[str, Any], max_workers: Any, error: type[Exception]
) -> None:
    fetch = AsyncMock(return_value=game_data)
    monkeypatch.setattr(StatCalcAsync, "_async_fetch_game_data_from_github", fetch)

    with pytest.raises(error, match="max_workers"):
        StatCalcAsync(game_data=game_data, max_workers=max_workers)
    with pytest.raises(error, match="max_workers"):
        await StatCalcAsync.create(max_workers=max_workers)
    fetch.assert_not_called()


# ── context and game data ────────────────────────────────────────────────

_CALLER_VALUE: contextvars.ContextVar[str] = contextvars.ContextVar("caller_value", default="unset")


async def test_the_callers_context_reaches_the_worker(monkeypatch: pytest.MonkeyPatch, calc: StatCalcAsync) -> None:
    seen: list[str] = []

    def char_stats(unit: dict[str, Any], datacron: Any = None) -> dict[str, Any]:
        seen.append(_CALLER_VALUE.get())
        return unit

    monkeypatch.setattr(calc, "calc_char_stats", char_stats)
    token = _CALLER_VALUE.set("from the caller")
    try:
        await calc.acalc_char_stats({})
    finally:
        _CALLER_VALUE.reset(token)

    assert seen == ["from the caller"]


async def test_a_player_list_uses_the_game_data_it_started_with(
    monkeypatch: pytest.MonkeyPatch, calc: StatCalcAsync, game_data: dict[str, Any], player: dict[str, Any]
) -> None:
    """As calc_player_stats does: game data loaded between two players applies from the next call."""
    renumbered = {**game_data, "gpTables": _doubled(game_data["gpTables"])}
    expected = _players(player, 2)
    StatCalcAsync(game_data=game_data).calc_player_stats(expected)
    after = StatCalcAsync(game_data=renumbered).calc_player_stats(copy.deepcopy(player))
    original = calc.calc_roster_stats

    def load_new_data_first(*args: Any) -> Any:
        monkeypatch.setattr(calc, "calc_roster_stats", original)
        calc.set_game_data(renumbered)
        return original(*args)

    monkeypatch.setattr(calc, "calc_roster_stats", load_new_data_first)

    assert await calc.acalc_player_stats(_players(player, 2)) == expected
    assert await calc.acalc_player_stats(copy.deepcopy(player)) == after != expected[0]


async def test_aset_game_data_builds_off_the_loop_and_swaps(
    monkeypatch: pytest.MonkeyPatch, calc: StatCalcAsync, game_data: dict[str, Any]
) -> None:
    threads: list[threading.Thread] = []
    build = calculator._GameData.build

    def recording_build(data: dict[str, Any]) -> Any:
        threads.append(threading.current_thread())
        return build(data)

    monkeypatch.setattr(calculator._GameData, "build", recording_build)
    other = {**game_data, "unitData": dict(game_data["unitData"])}

    await calc.aset_game_data(other)

    assert calc._unit_data is other["unitData"]
    assert [thread.name.startswith(f"{_PREFIX}_") for thread in threads] == [True]


async def test_aset_game_data_rejects_missing_tables_and_keeps_the_old_data(
    calc: StatCalcAsync, game_data: dict[str, Any]
) -> None:
    before = calc._data

    with pytest.raises(SwgohComlinkValueError, match="missing required table"):
        await calc.aset_game_data({**game_data, "gearData": None})

    assert calc._data is before


# ── player lists ─────────────────────────────────────────────────────────


async def test_a_player_list_is_offloaded_one_player_at_a_time(
    monkeypatch: pytest.MonkeyPatch, calc: StatCalcAsync, player: dict[str, Any]
) -> None:
    calls: list[str] = []
    recorder = _record(monkeypatch, calc, "calc_roster_stats")
    original = calc._run

    async def counting_run(*args: Any, **kwargs: Any) -> Any:
        calls.append("run")
        return await original(*args, **kwargs)

    monkeypatch.setattr(calc, "_run", counting_run)
    players = _players(player, 3)

    result = await calc.acalc_player_stats(players)

    assert result is players
    assert calls == ["run"] * 3
    assert len(recorder.threads) == 3


async def test_a_player_list_matches_the_sync_result(calc: StatCalcAsync, player: dict[str, Any]) -> None:
    players = _players(player, 3)
    players[1]["rosterUnit"] = players[1]["rosterUnit"][:50]

    result = await calc.acalc_player_stats(players)

    assert result is players
    expected = _players(player, 3)
    expected[1]["rosterUnit"] = expected[1]["rosterUnit"][:50]
    assert result == calc.calc_player_stats(expected)


async def test_a_failing_player_in_a_list_fails_as_the_sync_call_does(
    calc: StatCalcAsync, player: dict[str, Any]
) -> None:
    def payload() -> list[Any]:
        return [copy.deepcopy(player), "not a player", copy.deepcopy(player)]

    sync_players = payload()
    with pytest.raises(AttributeError) as sync_error:
        calc.calc_player_stats(sync_players)
    async_players = payload()
    with pytest.raises(AttributeError) as async_error:
        await calc.acalc_player_stats(async_players)

    assert str(async_error.value) == str(sync_error.value)
    assert async_players == sync_players
    assert any("stats" in u for u in async_players[0]["rosterUnit"])
    assert not any("stats" in u for u in async_players[2]["rosterUnit"])


async def test_an_empty_player_list_is_returned_as_is(calc: StatCalcAsync) -> None:
    players: list[dict[str, Any]] = []

    assert await calc.acalc_player_stats(players) is players


# ── cancellation ─────────────────────────────────────────────────────────


def _blocking(monkeypatch: pytest.MonkeyPatch, calc: StatCalcAsync) -> tuple[threading.Event, threading.Event]:
    """Make the next calc_roster_stats call wait for *release*; *started* is set when it begins."""
    started, release = threading.Event(), threading.Event()
    original = calc.calc_roster_stats

    def blocked(*args: Any) -> Any:
        monkeypatch.setattr(calc, "calc_roster_stats", original)
        started.set()
        release.wait(_TIMEOUT)
        return original(*args)

    monkeypatch.setattr(calc, "calc_roster_stats", blocked)
    return started, release


async def test_a_cancelled_player_list_stops_before_the_next_player(
    monkeypatch: pytest.MonkeyPatch, calc: StatCalcAsync, player: dict[str, Any], unit: dict[str, Any]
) -> None:
    started, release = _blocking(monkeypatch, calc)
    players = _players(player, 3)
    task = asyncio.create_task(calc.acalc_player_stats(players))
    assert await asyncio.to_thread(started.wait, _TIMEOUT)

    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    release.set()

    # The executor is still usable, and the running player was finished but no later one started.
    assert "stats" in await calc.acalc_char_stats(copy.deepcopy(unit))
    assert any("stats" in u for u in players[0]["rosterUnit"])
    assert not any("stats" in u for p in players[1:] for u in p["rosterUnit"])


async def test_a_cancelled_queued_call_never_runs(
    monkeypatch: pytest.MonkeyPatch, game_data: dict[str, Any], player: dict[str, Any]
) -> None:
    async with StatCalcAsync(game_data=game_data, max_workers=1) as calc:
        started, release = _blocking(monkeypatch, calc)
        first = asyncio.create_task(calc.acalc_roster_stats(copy.deepcopy(player["rosterUnit"])))
        assert await asyncio.to_thread(started.wait, _TIMEOUT)
        queued_roster = copy.deepcopy(player["rosterUnit"])
        queued = asyncio.create_task(calc.acalc_roster_stats(queued_roster))
        await asyncio.sleep(0)

        # Cancelled while the only worker is busy, so it is still waiting in the queue.
        queued.cancel()
        with pytest.raises(asyncio.CancelledError):
            await queued
        await asyncio.sleep(0)
        release.set()

        assert any("stats" in u for u in await first)
        assert not any("stats" in u for u in queued_roster)
        assert any("stats" in u for u in await calc.acalc_roster_stats(copy.deepcopy(player["rosterUnit"])))


# ── setup off the loop ───────────────────────────────────────────────────


async def test_create_parses_and_builds_off_the_loop(
    monkeypatch: pytest.MonkeyPatch, http_mock: HTTPMock, game_data: dict[str, Any]
) -> None:
    threads: dict[str, threading.Thread] = {}
    parse = calculator._GameDataDownload.parse
    build = calculator._GameData.build

    def recording_parse(self: Any) -> Any:
        threads["parse"] = threading.current_thread()
        return parse(self)

    def recording_build(data: dict[str, Any]) -> Any:
        threads["build"] = threading.current_thread()
        return build(data)

    monkeypatch.setattr(calculator._GameDataDownload, "parse", recording_parse)
    monkeypatch.setattr(calculator._GameData, "build", recording_build)
    http_mock.add_response(url=StatCalcAsync._DEFAULT_GAMEDATA_URL, json={"data": game_data})

    async with await StatCalcAsync.create() as calc:
        assert calc._unit_data == game_data["unitData"]

    assert set(threads) == {"parse", "build"}
    assert threading.current_thread() not in threads.values()


async def test_create_warns_about_the_legacy_backend_at_the_callers_line(
    monkeypatch: pytest.MonkeyPatch, http_mock: HTTPMock, game_data: dict[str, Any]
) -> None:
    monkeypatch.setattr(_base, "BACKEND", "httpx")
    monkeypatch.setattr(_base, "LEGACY_REASON", "httpx2 is not installed")
    http_mock.add_response(url=StatCalcAsync._DEFAULT_GAMEDATA_URL, json={"data": game_data})

    with pytest.warns(SwgohComlinkDeprecationWarning, match="legacy 'httpx' package") as record:
        calc = await StatCalcAsync.create()
    await calc.aclose()

    assert [warning.filename for warning in record] == [__file__]


async def test_the_async_builder_transforms_off_the_loop(monkeypatch: pytest.MonkeyPatch) -> None:
    threads: list[threading.Thread] = []
    transform = builder_async.GameDataBuilderAsync._build_game_data

    def recording_transform(raw: dict[str, Any]) -> dict[str, Any]:
        threads.append(threading.current_thread())
        return transform(raw)

    monkeypatch.setattr(builder_async.GameDataBuilderAsync, "_build_game_data", staticmethod(recording_transform))
    client = AsyncMock()
    client.get_game_data.return_value = {}

    result = await builder_async.GameDataBuilderAsync(client).build()

    assert set(result) == {"unitData", "gearData", "modSetData", "crTables", "gpTables", "relicData"}
    assert len(threads) == 1
    assert threads[0] is not threading.current_thread()


# ── copying, pickling and lifecycle ──────────────────────────────────────


@pytest.mark.parametrize("duplicate", [copy.copy, copy.deepcopy, lambda calc: pickle.loads(pickle.dumps(calc))])
async def test_a_copy_made_after_the_executor_started_gets_its_own(
    monkeypatch: pytest.MonkeyPatch,
    calc: StatCalcAsync,
    unit: dict[str, Any],
    duplicate: Callable[[StatCalcAsync], StatCalcAsync],
) -> None:
    expected = await calc.acalc_char_stats(copy.deepcopy(unit))
    # Set directly rather than with monkeypatch: the recorder must be gone before copying.
    original_recorder = _Recorder(calc.calc_char_stats)
    calc.__dict__["calc_char_stats"] = original_recorder
    await calc.acalc_char_stats(copy.deepcopy(unit))
    del calc.__dict__["calc_char_stats"]

    clone = duplicate(calc)
    clone_recorder = _record(monkeypatch, clone, "calc_char_stats")
    try:
        assert await clone.acalc_char_stats(copy.deepcopy(unit)) == expected
    finally:
        await clone.aclose()

    assert set(clone_recorder.threads).isdisjoint(original_recorder.threads)
    assert clone._executor is None
    assert await calc.acalc_char_stats(copy.deepcopy(unit)) == expected


async def test_aclose_stops_the_threads_and_a_later_call_starts_new_ones(
    monkeypatch: pytest.MonkeyPatch, calc: StatCalcAsync, unit: dict[str, Any]
) -> None:
    recorder = _record(monkeypatch, calc, "calc_char_stats")
    await calc.acalc_char_stats(copy.deepcopy(unit))
    first = recorder.threads[0]

    await calc.aclose()
    await calc.aclose()

    assert not first.is_alive()
    assert "stats" in await calc.acalc_char_stats(copy.deepcopy(unit))
    assert recorder.threads[1] is not first
    assert recorder.threads[1].name.startswith(f"{_PREFIX}_")


async def test_aclose_on_an_unused_calculator_does_nothing(game_data: dict[str, Any]) -> None:
    calc = StatCalcAsync(game_data=game_data)

    await calc.aclose()

    assert calc._executor is None


async def test_async_with_closes_the_calculator(
    monkeypatch: pytest.MonkeyPatch, game_data: dict[str, Any], unit: dict[str, Any]
) -> None:
    async with StatCalcAsync(game_data=game_data) as calc:
        recorder = _record(monkeypatch, calc, "calc_char_stats")
        await calc.acalc_char_stats(copy.deepcopy(unit))

    assert not recorder.threads[0].is_alive()


async def test_a_dropped_calculator_stops_its_threads_without_warnings(
    game_data: dict[str, Any], unit: dict[str, Any]
) -> None:
    calc = StatCalcAsync(game_data=game_data)
    threads: list[threading.Thread] = []

    def record_thread(*args: Any) -> None:
        threads.append(threading.current_thread())

    calc.__dict__["calc_char_stats"] = record_thread
    await calc.acalc_char_stats(copy.deepcopy(unit))

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        del calc
        gc.collect()
        await asyncio.to_thread(threads[0].join, _TIMEOUT)

    assert not threads[0].is_alive()
    assert caught == []


def test_an_unclosed_calculator_does_not_delay_interpreter_exit(tmp_path: Path) -> None:
    script = tmp_path / "unclosed.py"
    script.write_text(
        textwrap.dedent(
            f"""
            import asyncio, json, pathlib
            from swgoh_comlink.StatCalc.calculator_async import StatCalcAsync

            game_data = json.loads(pathlib.Path({str(_RESOURCES / "gameData.json")!r}).read_text())["data"]
            calc = StatCalcAsync(game_data=game_data, max_workers=2)
            unit = {{"defId": "BOSSK", "rarity": 7, "level": 85, "gear": 13}}
            print("stats" in asyncio.run(calc.acalc_char_stats(unit)))
            """
        )
    )

    done = subprocess.run(
        [sys.executable, "-W", "error", str(script)], capture_output=True, text=True, timeout=_TIMEOUT, check=False
    )

    assert (done.returncode, done.stdout.strip(), done.stderr) == (0, "True", "")


async def test_async_with_closes_the_calculator_when_the_body_raises(
    monkeypatch: pytest.MonkeyPatch, game_data: dict[str, Any], unit: dict[str, Any]
) -> None:
    calc = StatCalcAsync(game_data=game_data)
    recorder = _record(monkeypatch, calc, "calc_char_stats")

    with pytest.raises(LookupError, match="raised in the body"):
        async with calc:
            await calc.acalc_char_stats(copy.deepcopy(unit))
            raise LookupError("raised in the body")

    assert calc._executor is None
    assert not recorder.threads[0].is_alive()


async def test_a_player_list_in_flight_when_aclose_runs_completes(
    monkeypatch: pytest.MonkeyPatch, calc: StatCalcAsync, player: dict[str, Any]
) -> None:
    started, release = _blocking(monkeypatch, calc)
    players = _players(player, 3)
    task = asyncio.create_task(calc.acalc_player_stats(players))
    assert await asyncio.to_thread(started.wait, _TIMEOUT)

    closing = asyncio.create_task(calc.aclose())
    await asyncio.sleep(0)
    release.set()
    await closing

    assert await task is players
    expected = _players(player, 3)
    calc.calc_player_stats(expected)
    assert players == expected


async def test_a_call_after_the_executor_was_shut_down_elsewhere_gets_a_new_one(
    monkeypatch: pytest.MonkeyPatch, calc: StatCalcAsync, unit: dict[str, Any]
) -> None:
    """What a call sees when an aclose() in another thread shuts the executor down just before it submits."""
    expected = await calc.acalc_char_stats(copy.deepcopy(unit))
    old = calc._get_executor()
    old.shutdown()
    recorder = _record(monkeypatch, calc, "calc_char_stats")

    assert await calc.acalc_char_stats(copy.deepcopy(unit)) == expected
    assert calc._executor is not old
    assert len(recorder.threads) == 1


async def test_a_runtime_error_from_the_calculation_is_not_retried(
    monkeypatch: pytest.MonkeyPatch, calc: StatCalcAsync
) -> None:
    calls: list[None] = []

    def fails(*args: Any) -> Any:
        calls.append(None)
        raise RuntimeError("cannot schedule new futures after shutdown")

    monkeypatch.setattr(calc, "calc_char_stats", fails)

    with pytest.raises(RuntimeError, match="cannot schedule"):
        await calc.acalc_char_stats({})
    assert len(calls) == 1


async def test_aclose_in_another_thread_between_lookup_and_submit(
    monkeypatch: pytest.MonkeyPatch, calc: StatCalcAsync, unit: dict[str, Any]
) -> None:
    """The race: another thread's aclose() shuts down the executor a call has just looked up."""
    expected = await calc.acalc_char_stats(copy.deepcopy(unit))
    get_executor = calc._get_executor
    closed: list[Any] = []

    def close_after_lookup() -> Any:
        executor = get_executor()
        if not closed:
            closer = threading.Thread(target=lambda: asyncio.run(calc.aclose()))
            closer.start()
            closer.join(_TIMEOUT)
            closed.append(executor)
        return executor

    monkeypatch.setattr(calc, "_get_executor", close_after_lookup)

    assert await calc.acalc_char_stats(copy.deepcopy(unit)) == expected
    assert len(closed) == 1
    assert calc._executor is not None
    assert calc._executor is not closed[0]


class _OverridesPlayerStats(StatCalcAsync):
    """A user subclass that customises calc_player_stats."""

    seen: list[Any]

    def calc_player_stats(
        self,
        players: wire.PlayerProfile | dict[str, Any] | list[wire.PlayerProfile] | list[dict[str, Any]],
        datacron_id: str | None = None,
    ) -> Any:
        self.seen.append(players)
        return super().calc_player_stats(players, datacron_id)


async def test_an_overridden_calc_player_stats_gets_the_whole_list(
    game_data: dict[str, Any], player: dict[str, Any]
) -> None:
    async with _OverridesPlayerStats(game_data=game_data) as calc:
        calc.seen = []
        players = _players(player, 2)

        assert await calc.acalc_player_stats(players) is players

    assert len(calc.seen) == 1
    assert calc.seen[0] is players
    expected = _players(player, 2)
    StatCalcAsync(game_data=game_data).calc_player_stats(expected)
    assert players == expected


class _PredatesMaxWorkers(StatCalcAsync):
    """A user subclass whose __init__ was written before max_workers existed."""

    def __init__(self, game_data: dict[str, Any] | None = None) -> None:
        super().__init__(game_data=game_data)


async def test_create_on_a_subclass_without_max_workers(game_data: dict[str, Any]) -> None:
    calc = await _PredatesMaxWorkers.create(game_data=game_data)
    await calc.aclose()

    assert isinstance(calc, _PredatesMaxWorkers)
    with pytest.raises(TypeError, match="max_workers"):
        await _PredatesMaxWorkers.create(game_data=game_data, max_workers=2)


_CHILD_TIMEOUT = 10


def _exit_code_of(pid: int) -> int:
    """Wait up to _TIMEOUT for child *pid*, killing it if it has not exited by then; return its exit code."""
    deadline = time.monotonic() + _TIMEOUT
    while time.monotonic() < deadline:
        done, status = os.waitpid(pid, os.WNOHANG)
        if done:
            return os.waitstatus_to_exitcode(status)
        time.sleep(0.02)
    os.kill(pid, 9)
    os.waitpid(pid, 0)
    pytest.fail("the forked child did not exit")


@pytest.mark.skipif(not hasattr(os, "fork"), reason="needs os.fork")
@pytest.mark.filterwarnings(r"ignore:.*use of fork\(\) may lead to deadlocks:DeprecationWarning")
def test_a_forked_child_starts_its_own_executor(game_data: dict[str, Any], player: dict[str, Any]) -> None:
    roster = player["rosterUnit"][:20]
    calc = StatCalcAsync(game_data=game_data)
    # Starts the parent's worker thread, which the child does not inherit.
    expected = asyncio.run(calc.acalc_roster_stats(copy.deepcopy(roster)))
    try:
        pid = os.fork()
        if pid == 0:
            code = 2
            try:
                result = asyncio.run(asyncio.wait_for(calc.acalc_roster_stats(copy.deepcopy(roster)), _CHILD_TIMEOUT))
                code = 0 if result == expected else 1
            finally:
                os._exit(code)
        exit_code = _exit_code_of(pid)
    finally:
        asyncio.run(calc.aclose())

    # 0: correct result; 1: wrong result; 2: the call raised or timed out.
    assert exit_code == 0


# ── one timing check ─────────────────────────────────────────────────────


async def test_gathered_players_leave_the_event_loop_responsive(calc: StatCalcAsync, player: dict[str, Any]) -> None:
    """Many calls at once used to convoy on the GIL and hold the loop for hundreds of milliseconds."""
    players = _players(player, 8)
    lateness: list[float] = []
    stop = asyncio.Event()

    async def ticker() -> None:
        while not stop.is_set():
            due = time.perf_counter() + 0.005
            await asyncio.sleep(0.005)
            lateness.append(time.perf_counter() - due)

    gc.collect()
    gc.freeze()
    task = asyncio.create_task(ticker())
    await asyncio.sleep(0)
    try:
        await asyncio.gather(*(calc.acalc_player_stats(p) for p in players))
    finally:
        stop.set()
        await task
        gc.unfreeze()

    assert all(any("stats" in u for u in p["rosterUnit"]) for p in players)
    assert max(lateness) < (0.25 if os.environ.get("CI") else 0.1), f"tick late by {max(lateness) * 1000:.1f} ms"
