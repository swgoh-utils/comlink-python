"""Thread safety of the pieces that threads share: ``StatCalc``, the pacer and the sync client.

The tests in the first half need no threads. They load other game data from inside a running
calculation, which is the same interleaving another thread can produce, at a known point every
time. The second half runs real threads, which a free-threaded Python build runs in parallel.
"""

from __future__ import annotations

import copy
import hashlib
import hmac
import json
import pickle
import sys
import threading
import time
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import pytest

from swgoh_comlink import RetryPolicy, StatCalc, SwgohComlink, retry
from swgoh_comlink._http import httpx
from swgoh_comlink.retry import _Pacer
from swgoh_comlink.StatCalc import calculator
from tests.http_mock import HTTPMock

_PLAYER_FILE = Path(__file__).resolve().parent.parent / "resources" / "example-player.json"
_THREADS = 8
_TIMEOUT = 30


# ── Fixtures and helpers ─────────────────────────────────────────────────


def _renumbered(value: Any) -> Any:
    """Return a copy of *value* with every number in it changed."""
    if isinstance(value, dict):
        return {key: _renumbered(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_renumbered(item) for item in value]
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return value
    return value * 2 + 1


@pytest.fixture(scope="module")
def other_game_data(game_data: dict[str, Any]) -> dict[str, Any]:
    """Game data whose every table gives different numbers from ``game_data`` for the same unit.

    A result calculated from a mix of the two matches neither of them.
    """
    stat_tables = ("gearLvl", "stats", "crewStats")
    return {
        **game_data,
        "unitData": {
            unit_id: {key: _renumbered(value) if key in stat_tables else value for key, value in meta.items()}
            for unit_id, meta in game_data["unitData"].items()
        },
        **{table: _renumbered(game_data[table]) for table in ("gearData", "relicData", "crTables", "gpTables")},
    }


@pytest.fixture(scope="module")
def roster() -> list[dict[str, Any]]:
    """The example player's roster, in raw game format. Do not mutate: tests calculate on copies."""
    roster: list[dict[str, Any]] = json.loads(_PLAYER_FILE.read_text())["rosterUnit"]
    return roster


@pytest.fixture(scope="module")
def units(roster: list[dict[str, Any]], game_data: dict[str, Any]) -> list[dict[str, Any]]:
    """Forty characters from the roster followed by five ships they fully crew."""

    def def_id(unit: dict[str, Any]) -> str:
        return str(unit["definitionId"]).split(":")[0]

    unit_data = game_data["unitData"]
    ships = [unit for unit in roster if unit_data[def_id(unit)]["combatType"] == 2 and unit_data[def_id(unit)]["crew"]]
    ships = ships[:5]
    crew = dict.fromkeys(member for ship in ships for member in unit_data[def_id(ship)]["crew"])
    characters = [unit for unit in roster if def_id(unit) in crew]
    characters += [unit for unit in roster if unit_data[def_id(unit)]["combatType"] == 1 and def_id(unit) not in crew]
    return [*characters[:40], *ships]


@pytest.fixture(scope="module")
def relic_unit(roster: list[dict[str, Any]]) -> dict[str, Any]:
    """A character with a relic and mods, so its stats draw on the unit, relic, CR and GP tables."""
    return next(u for u in roster if (u.get("relic") or {}).get("currentTier", 0) > 4 and u.get("equippedStatMod"))


@pytest.fixture(scope="module")
def geared_unit(relic_unit: dict[str, Any], game_data: dict[str, Any]) -> dict[str, Any]:
    """The same character at gear tier 10 with four pieces equipped, so its stats also draw on the gear table."""
    def_id = relic_unit["definitionId"].split(":")[0]
    pieces = game_data["unitData"][def_id]["gearLvl"]["10"]["gear"][:4]
    return {
        **relic_unit,
        "currentTier": 10,
        "relic": None,
        "equipment": [{"equipmentId": gear_id, "slot": slot} for slot, gear_id in enumerate(pieces)],
    }


@pytest.fixture(autouse=True)
def _frequent_thread_switches() -> Iterator[None]:
    """Switch threads far more often than every 5 ms, so a build with the GIL interleaves them too."""
    interval = sys.getswitchinterval()
    sys.setswitchinterval(1e-4)
    yield
    sys.setswitchinterval(interval)


def _result(calc: StatCalc, unit: dict[str, Any]) -> tuple[Any, Any]:
    """The stats and GP *calc* gives a copy of *unit*."""
    done = calc.calc_char_stats(copy.deepcopy(unit))
    return done["stats"], done["gp"]


def _roster_result(calc: StatCalc, units: list[dict[str, Any]]) -> list[tuple[Any, Any]]:
    done = calc.calc_player_stats({"rosterUnit": copy.deepcopy(units)})
    assert isinstance(done, dict)
    return [(unit.get("stats"), unit.get("gp")) for unit in done["rosterUnit"]]


class _RunsOnFirstWalk(list):
    """A unit's equipment list that runs *action* the first time the calculator walks it.

    The calculator walks the equipment after it has read the unit's base stats and before it reads
    the gear, relic, CR and GP tables, so *action* runs in the middle of the calculation.
    """

    def __init__(self, items: list[Any], action: Callable[[], None]) -> None:
        super().__init__(items)
        self._action: Callable[[], None] | None = action

    def __iter__(self) -> Iterator[Any]:
        action, self._action = self._action, None
        if action is not None:
            action()
        return super().__iter__()


def _interrupted(unit: dict[str, Any], action: Callable[[], None]) -> dict[str, Any]:
    """A copy of *unit* whose calculation runs *action* part way through."""
    interrupted = copy.deepcopy(unit)
    interrupted["equipment"] = _RunsOnFirstWalk(interrupted.get("equipment") or [], action)
    return interrupted


def _in_threads(count: int, target: Callable[[int], Any]) -> list[Any]:
    """Run ``target(index)`` in *count* threads that start together; return the results in index order.

    An exception raised in any thread is raised here.
    """
    barrier = threading.Barrier(count)

    def run(index: int) -> Any:
        barrier.wait(timeout=_TIMEOUT)
        return target(index)

    with ThreadPoolExecutor(max_workers=count) as pool:
        return list(pool.map(run, range(count), timeout=_TIMEOUT))


# ── StatCalc: one set of game data per calculation ───────────────────────


@pytest.mark.parametrize("unit_fixture", ["relic_unit", "geared_unit"])
def test_game_data_loaded_during_a_calculation_does_not_change_it(
    request: pytest.FixtureRequest, game_data: dict[str, Any], other_game_data: dict[str, Any], unit_fixture: str
):
    unit = request.getfixturevalue(unit_fixture)
    before = _result(StatCalc(game_data=game_data), unit)
    after = _result(StatCalc(game_data=other_game_data), unit)
    assert before != after

    calc = StatCalc(game_data=game_data)
    done = calc.calc_char_stats(_interrupted(unit, lambda: calc.set_game_data(other_game_data)))

    # Not a mix of the base stats read before set_game_data and the tables read after it.
    assert (done["stats"], done["gp"]) == before
    # The next calculation uses the game data loaded during the first.
    assert _result(calc, unit) == after


def test_game_data_loaded_during_a_roster_calculation_applies_from_the_next_call(
    game_data: dict[str, Any], other_game_data: dict[str, Any], units: list[dict[str, Any]]
):
    before = _roster_result(StatCalc(game_data=game_data), units)
    after = _roster_result(StatCalc(game_data=other_game_data), units)
    assert all(old != new for old, new in zip(before, after, strict=True))

    calc = StatCalc(game_data=game_data)
    interrupted = [_interrupted(units[0], lambda: calc.set_game_data(other_game_data)), *copy.deepcopy(units[1:])]
    done = calc.calc_player_stats({"rosterUnit": interrupted})
    assert isinstance(done, dict)

    # Every unit, including the ones calculated after set_game_data ran, uses the first game data.
    assert [(unit.get("stats"), unit.get("gp")) for unit in done["rosterUnit"]] == before
    assert _roster_result(calc, units) == after


def test_a_calculator_used_inside_another_calculation_keeps_its_own_game_data(
    game_data: dict[str, Any], other_game_data: dict[str, Any], relic_unit: dict[str, Any]
):
    outer = StatCalc(game_data=game_data)
    inner = StatCalc(game_data=other_game_data)
    inner_results: list[tuple[Any, Any]] = []

    done = outer.calc_char_stats(_interrupted(relic_unit, lambda: inner_results.append(_result(inner, relic_unit))))

    assert inner_results == [_result(StatCalc(game_data=other_game_data), relic_unit)]
    assert (done["stats"], done["gp"]) == _result(StatCalc(game_data=game_data), relic_unit)


def test_a_failed_calculation_does_not_keep_its_game_data(
    game_data: dict[str, Any], other_game_data: dict[str, Any], relic_unit: dict[str, Any]
):
    calc = StatCalc(game_data=game_data)

    with pytest.raises(KeyError, match="NO_SUCH_UNIT"):
        calc.calc_char_stats({**copy.deepcopy(relic_unit), "definitionId": "NO_SUCH_UNIT:SEVEN_STAR"})

    assert calculator._ACTIVE_CALL.get() is None
    calc.set_game_data(other_game_data)
    assert _result(calc, relic_unit) == _result(StatCalc(game_data=other_game_data), relic_unit)


def test_loaded_tables_cannot_be_assigned_one_at_a_time(game_data: dict[str, Any]):
    calc = StatCalc(game_data=game_data)

    with pytest.raises(AttributeError):
        calc._gp_tables = {}

    assert calc._gp_tables is game_data["gpTables"]


@pytest.mark.parametrize("duplicate", [copy.copy, copy.deepcopy, lambda calc: pickle.loads(pickle.dumps(calc))])
def test_a_copied_or_pickled_calculator_still_calculates(
    game_data: dict[str, Any], relic_unit: dict[str, Any], duplicate: Callable[[StatCalc], StatCalc]
):
    calc = StatCalc(game_data=game_data)

    assert _result(duplicate(calc), relic_unit) == _result(calc, relic_unit)


# ── StatCalc: real threads ───────────────────────────────────────────────


def test_threads_sharing_a_calculator_get_the_serial_result(game_data: dict[str, Any], units: list[dict[str, Any]]):
    calc = StatCalc(game_data=game_data)
    expected = _roster_result(calc, units)

    results = _in_threads(_THREADS, lambda _: [_roster_result(calc, units) for _ in range(3)])

    assert all(result == expected for thread_results in results for result in thread_results)


def test_set_game_data_while_other_threads_calculate(
    game_data: dict[str, Any],
    other_game_data: dict[str, Any],
    relic_unit: dict[str, Any],
    geared_unit: dict[str, Any],
):
    units = [relic_unit, geared_unit]
    old, new = StatCalc(game_data=game_data), StatCalc(game_data=other_game_data)
    allowed = [(_result(old, unit), _result(new, unit)) for unit in units]

    calc = StatCalc(game_data=game_data)
    readers = 3
    seconds = 0.5
    still_calculating = readers
    count_lock = threading.Lock()
    finished = threading.Event()

    # The readers calculate for a fixed time and the swapping thread swaps until they stop, so the
    # test's length does not depend on which thread the scheduler favours. (With the GIL and coverage
    # tracing, a swapping thread that had to finish a fixed number of swaps while the readers kept
    # calculating was starved for minutes.)
    def calculate() -> int:
        """Return how many results matched neither game data."""
        nonlocal still_calculating
        mixed = 0
        deadline = time.monotonic() + seconds
        try:
            while True:
                for unit, results in zip(units, allowed, strict=True):
                    mixed += _result(calc, unit) not in results
                if time.monotonic() >= deadline:
                    break
        finally:
            with count_lock:
                still_calculating -= 1
                if still_calculating == 0:
                    finished.set()
        return mixed

    def swap() -> int:
        """Swap the game data back and forth until every reader is done; return how many swaps ran."""
        swaps = 0
        while not finished.is_set():
            calc.set_game_data(other_game_data if swaps % 2 == 0 else game_data)
            swaps += 1
        return swaps

    swaps, *mixed = _in_threads(readers + 1, lambda index: swap() if index == 0 else calculate())

    assert swaps > 0
    assert sum(mixed) == 0


# ── Pacer ────────────────────────────────────────────────────────────────


def test_threads_reserving_together_get_slots_one_interval_apart(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(retry, "_clock", lambda: 0.0)
    pacer = _Pacer(1.0, frozenset())
    per_thread = 50

    waits = _in_threads(_THREADS, lambda _: [pacer.reserve("comlink:player", "player") for _ in range(per_thread)])

    # With the clock stopped, the nth reservation waits exactly n intervals: none shared, none skipped.
    assert sorted(wait for thread_waits in waits for wait in thread_waits) == [
        float(slot) for slot in range(_THREADS * per_thread)
    ]


def test_slots_given_back_by_threads_leave_the_kept_ones_one_interval_apart(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(retry, "_clock", lambda: 0.0)
    pacer = _Pacer(1.0, frozenset())
    per_thread = 50

    def reserve_and_give_back_every_other(_: int) -> list[float]:
        kept = []
        for count in range(per_thread):
            wait, release = pacer.reserve_slot("comlink:player", "player")
            if count % 2:
                release()
            else:
                kept.append(wait)
        return kept

    kept = sorted(wait for waits in _in_threads(_THREADS, reserve_and_give_back_every_other) for wait in waits)

    assert len(kept) == _THREADS * per_thread // 2
    assert all(later - earlier >= 1.0 for earlier, later in zip(kept, kept[1:], strict=False))
    # The queue holds exactly the kept slots, so the next caller waits one interval after the last of them.
    assert pacer.reserve("comlink:player", "player") == kept[-1] + 1.0


def test_threads_holding_an_endpoint_together_keep_the_longest_hold(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(retry, "_clock", lambda: 0.0)
    pacer = _Pacer(0.0, frozenset())

    _in_threads(
        _THREADS, lambda index: [pacer.hold("comlink:player", "player", index * 100 + step + 1) for step in range(100)]
    )

    assert pacer.reserve("comlink:player", "player") == float(_THREADS * 100)


# ── Sync client shared between threads ───────────────────────────────────


def _signature(request: httpx.Request, secret_key: str) -> str:
    """The HMAC signature the comlink service would compute for *request*."""
    signer = hmac.new(secret_key.encode(), digestmod=hashlib.sha256)
    signer.update(request.headers["X-Date"].encode())
    signer.update(request.method.encode())
    signer.update(request.url.path.encode())
    signer.update(hashlib.md5(request.content).hexdigest().encode())  # noqa: S324
    return signer.hexdigest()


def test_threads_sharing_a_client_each_get_the_response_to_their_own_request(http_mock: HTTPMock):
    def echo(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"allyCode": json.loads(request.content)["payload"]["allyCode"]})

    http_mock.add_callback(echo, url="http://localhost:3000/player", is_reusable=True)
    per_thread = 25

    def fetch(index: int) -> list[tuple[str, str]]:
        allycodes = [str(100_000_000 + index * 1000 + count) for count in range(per_thread)]
        return [(allycode, client.get_player(allycode=allycode)["allyCode"]) for allycode in allycodes]

    with SwgohComlink(access_key="public", secret_key="secret", retry=RetryPolicy(min_interval=0.0005)) as client:
        answers = [pair for pairs in _in_threads(_THREADS, fetch) for pair in pairs]

    assert all(asked == answered for asked, answered in answers)
    requests = http_mock.get_requests()
    assert len(requests) == _THREADS * per_thread
    assert all(
        request.headers["Authorization"] == f"HMAC-SHA256 Credential=public,Signature={_signature(request, 'secret')}"
        for request in requests
    )
