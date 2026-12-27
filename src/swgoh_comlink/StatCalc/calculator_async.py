from __future__ import annotations

import asyncio
import contextvars
import functools
import logging
import os
import sys
import threading
import weakref
from collections.abc import Callable, Iterable, Mapping
from concurrent.futures import ThreadPoolExecutor
from types import TracebackType
from typing import Any, ParamSpec, Self, TypeVar, overload

from .._base import _warn_legacy_backend
from .._http import httpx
from .._modelguard import rejects_models
from .._wiretypes import WirePlayerProfile, WireUnit
from ..exceptions import SwgohComlinkTypeError, SwgohComlinkValueError
from .calculator import (
    _ACTIVE_CALL,
    _GAMEDATA_TIMEOUT,
    StatCalc,
    _check_fetch_options,
    _era_tables,
    _GameDataDownload,
)

# Worker threads are named "<prefix>_<n>".
_THREAD_NAME_PREFIX = "swgoh-statcalc"
# Largest default worker count on a free-threaded build.
_MAX_DEFAULT_WORKERS = 8
# Guards creating and releasing calculators' executors. Module level rather than per instance, so
# calculators stay copyable and picklable; it is held only for the few statements that swap them.
_EXECUTOR_LOCK = threading.Lock()
# How many executors one call tries before giving up, when each it submits to has been shut down by
# an aclose() in another thread in the meantime.
_SUBMIT_ATTEMPTS = 3

_P = ParamSpec("_P")
_R = TypeVar("_R")


def _new_lock_after_fork() -> None:
    """Replace the executor lock in a forked child, where a thread of the parent may have held it."""
    global _EXECUTOR_LOCK
    _EXECUTOR_LOCK = threading.Lock()


if hasattr(os, "register_at_fork"):
    os.register_at_fork(after_in_child=_new_lock_after_fork)


def _shutdown_in_owner(executor: ThreadPoolExecutor, owner_pid: int) -> None:
    """Shut *executor* down without waiting, unless this is a forked child, where its threads never existed."""
    if os.getpid() == owner_pid:
        executor.shutdown(wait=False)


def _default_max_workers() -> int:
    """Worker count for ``max_workers=None``: 1 with the GIL, a few on a free-threaded build.

    With the GIL, CPU-bound threads only take turns, and each extra one adds to the time the event
    loop thread waits for the GIL. One worker queues the calculations instead.
    """
    is_gil_enabled = getattr(sys, "_is_gil_enabled", None)
    if is_gil_enabled is None or is_gil_enabled():
        return 1
    process_cpu_count = getattr(os, "process_cpu_count", os.cpu_count)
    return max(1, min(_MAX_DEFAULT_WORKERS, process_cpu_count() or 1))


def _check_max_workers(max_workers: object) -> None:
    """Raise unless *max_workers* is ``None`` or a positive ``int`` (``bool`` excluded)."""
    if max_workers is None:
        return
    if isinstance(max_workers, bool) or not isinstance(max_workers, int):
        raise SwgohComlinkTypeError(f"max_workers must be an int or None, not {type(max_workers).__name__}")
    if max_workers < 1:
        raise SwgohComlinkValueError(f"max_workers must be at least 1, got {max_workers}")


class StatCalcAsync(StatCalc):
    """Async-capable SWGOH stat calculator.

    Game data is fetched with ``httpx2.AsyncClient`` instead of the blocking
    ``httpx2.Client``. Both apply the same size cap and SHA-256 check.

    Stat calculation is CPU-bound: a full roster takes tens of milliseconds.
    Use the ``acalc_*`` methods (:meth:`acalc_char_stats`,
    :meth:`acalc_ship_stats`, :meth:`acalc_roster_stats`,
    :meth:`acalc_player_stats`) from async code; they run the matching
    ``calc_*`` method on the calculator's own worker threads, so the event
    loop keeps running. The inherited synchronous ``calc_*`` methods still
    work but block the loop while they run.

    The worker threads (named ``swgoh-statcalc_<n>``) start on the first
    ``acalc_*`` call. By default there is one when the interpreter has the
    GIL: concurrent ``acalc_*`` calls on one calculator are queued and run one
    at a time, so ``asyncio.gather`` over them is no faster than awaiting them
    in turn. Many threads computing at once with the GIL take no less time in
    total, and they keep the event loop waiting for the GIL far longer. On a
    free-threaded build, where threads run in parallel, the default is one per
    CPU, at most 8. Set *max_workers* to choose.

    :meth:`aclose`, or ``async with``, stops the worker threads. Closing is
    optional: the threads also stop once the calculator is garbage collected,
    and they never keep the interpreter from exiting. An ``acalc_*`` call
    after :meth:`aclose` starts new worker threads, and so does the first
    call in a child process forked from one that used the calculator.

    The game data tables are only read during calculation, so concurrent
    ``acalc_*`` calls on one instance are safe. :meth:`set_game_data` and
    :meth:`aset_game_data` may be called while calculations are running: a
    calculation that has already started finishes with the game data it
    started with. Each call updates its input in place from a worker thread:
    do not read or change that input until the call returns. Cancelling the
    awaiting task does not stop a calculation that has started, which still
    finishes updating its input; a call still waiting in the queue is dropped.

    Because ``__init__`` cannot be ``async``, use the :meth:`create`
    classmethod factory when game data needs to be fetched from GitHub:

    .. code-block:: python

        calc = await StatCalcAsync.create()

    If you already have game data loaded, pass it directly:

    .. code-block:: python

        calc = StatCalcAsync(game_data=my_data)

    Args:
        game_data: Game data payload. **Required** — use :meth:`create`
            for automatic async fetching.
        max_workers: Keyword-only. Number of worker threads for the
            ``acalc_*`` methods. ``None`` picks 1 with the GIL, or one per
            CPU (at most 8) on a free-threaded build.
    """

    _LOGGER = logging.getLogger(__name__)

    _max_workers: int | None = None
    # Created on first use, in the process that uses it; never copied or pickled (see __getstate__).
    _executor: ThreadPoolExecutor | None = None
    _executor_finalizer: weakref.finalize | None = None
    _executor_pid: int | None = None

    def __init__(self, game_data: dict[str, Any] | None = None, *, max_workers: int | None = None) -> None:
        """Initialize with pre-loaded game data.

        Unlike the sync :class:`StatCalc`, this constructor does **not**
        auto-fetch from GitHub.  Use :meth:`create` for that.

        Args:
            game_data: Game data payload containing unit, gear, CR, GP,
                relic, and mod set tables.
            max_workers: Number of worker threads for the ``acalc_*`` methods,
                or ``None`` for the default (see the class docstring).

        Raises:
            SwgohComlinkValueError: *game_data* is ``None``. Fetching game data
                would block the event loop, so use ``await StatCalcAsync.create()``.
                Or *max_workers* is less than 1.
            SwgohComlinkTypeError: *max_workers* is not an ``int`` or ``None``.
        """
        if game_data is None:
            raise SwgohComlinkValueError(
                "StatCalcAsync requires game_data and never fetches it from __init__; "
                "pass game_data=... or use `await StatCalcAsync.create()` to fetch it asynchronously"
            )
        _check_max_workers(max_workers)
        self._max_workers = max_workers
        super().__init__(game_data=game_data)

    def __getstate__(self) -> dict[str, Any]:
        """Leave the executor out: a copy or unpickled calculator starts its own on first use."""
        state = self.__dict__.copy()
        for name in ("_executor", "_executor_finalizer", "_executor_pid"):
            state.pop(name, None)
        return state

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        """Stop the worker threads, after the calculations already queued on them finish.

        Safe to call more than once, from any thread, and on a calculator whose
        worker threads never started. Calling it is optional (see the class
        docstring). An ``acalc_*`` call made afterwards starts new worker
        threads. It waits only for the calls already queued on the worker
        threads: a player list that :meth:`acalc_player_stats` is still feeding
        to them one player at a time starts new worker threads for its next
        player, so the calculator may not be idle when this returns.
        """
        with _EXECUTOR_LOCK:
            executor, pid = self._detach_executor()
        if executor is not None and pid == os.getpid():
            # Joining the threads blocks, so wait for them off the event loop.
            await asyncio.to_thread(executor.shutdown, wait=True)

    def _detach_executor(self) -> tuple[ThreadPoolExecutor | None, int | None]:
        """Forget the cached executor without shutting it down; return it and the pid it belongs to.

        The caller holds ``_EXECUTOR_LOCK``.
        """
        executor, pid, finalizer = self._executor, self._executor_pid, self._executor_finalizer
        self._executor = self._executor_finalizer = self._executor_pid = None
        if finalizer is not None:
            finalizer.detach()
        return executor, pid

    def _get_executor(self) -> ThreadPoolExecutor:
        """Return this calculator's executor, creating it on first use in this process."""
        executor = self._executor
        if executor is not None and self._executor_pid == os.getpid():
            return executor
        with _EXECUTOR_LOCK:
            executor = self._executor
            if executor is not None and self._executor_pid == os.getpid():
                return executor
            # An executor from before a fork: its threads do not exist in this child, though it still counts
            # them, so work submitted to it would never run. Shutting it down could block, so just drop it.
            self._detach_executor()
            pid = os.getpid()
            max_workers = _default_max_workers() if self._max_workers is None else self._max_workers
            executor = ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix=_THREAD_NAME_PREFIX)
            # The idle threads stop when the calculator is collected, rather than whenever the executor
            # itself happens to be.
            self._executor_finalizer = weakref.finalize(self, _shutdown_in_owner, executor, pid)
            self._executor_pid = pid
            self._executor = executor
        return executor

    def _forget_shut_down_executor(self, executor: ThreadPoolExecutor) -> None:
        """Drop *executor*, which refused new work, unless the cached one has already been replaced."""
        with _EXECUTOR_LOCK:
            if self._executor is executor:
                self._detach_executor()

    async def _run(
        self, context: contextvars.Context | None, func: Callable[_P, _R], *args: _P.args, **kwargs: _P.kwargs
    ) -> _R:
        """Run ``func(*args, **kwargs)`` on the calculator's executor in *context* (default: a copy of the caller's).

        ``run_in_executor`` does not carry the caller's context variables into the worker the way
        :func:`asyncio.to_thread` does, and the calculation reads the game data it is pinned to from one.
        """
        if context is None:
            context = contextvars.copy_context()
        call = functools.partial(context.run, func, *args, **kwargs)
        loop = asyncio.get_running_loop()
        for _ in range(_SUBMIT_ATTEMPTS - 1):
            executor = self._get_executor()
            try:
                # Only submits: the RuntimeError caught here is the executor refusing work because an
                # aclose() in another thread shut it down after _get_executor returned it. Nothing has run.
                future = loop.run_in_executor(executor, call)
            except RuntimeError:
                self._forget_shut_down_executor(executor)
                continue
            # Awaited outside the try, so an error raised by the calculation itself is never retried.
            return await future
        return await loop.run_in_executor(self._get_executor(), call)

    @classmethod
    async def create(
        cls,
        game_data: dict[str, Any] | None = None,
        *,
        game_data_url: str | None = None,
        expected_sha256: str | None = None,
        max_workers: int | None = None,
    ) -> StatCalcAsync:
        """Factory method to create a :class:`StatCalcAsync` instance.

        If *game_data* is ``None``, the latest payload is fetched
        asynchronously from the swgoh-utils GitHub repository, with the Era
        and Overcharge data published beside it. Parsing the
        download and building the calculator's tables run in a worker thread,
        so the event loop keeps running.

        Args:
            game_data: Optional pre-loaded game data payload.
            game_data_url: URL to fetch the game data from when *game_data* is
                omitted. Defaults to the latest ``main`` of swgoh-utils/gamedata.
                Only this one file is fetched, so Overcharge needs it to hold
                those tables.
            expected_sha256: Hex SHA-256 digest the fetched body must match. As
                it covers one file, no other is fetched: the Era and Overcharge
                data is left out.
            max_workers: Number of worker threads for the ``acalc_*`` methods,
                or ``None`` for the default (see the class docstring). Passed
                to ``cls`` only when given: on a subclass whose ``__init__``
                does not accept it, giving it raises that ``TypeError``.

        Returns:
            A fully initialized :class:`StatCalcAsync` instance.

        Raises:
            SwgohComlinkValueError: *expected_sha256* is malformed, a fetch option
                is combined with *game_data*, the fetched body is larger than
                64 MiB, its digest does not match *expected_sha256*, or
                *max_workers* is less than 1.
            SwgohComlinkTypeError: *max_workers* is not an ``int`` or ``None``.
            RuntimeError: The game data could not be fetched or parsed.
        """
        expected_sha256 = _check_fetch_options(game_data, game_data_url, expected_sha256)
        _check_max_workers(max_workers)
        if game_data is None:
            cls._LOGGER.info("No game data provided, loading from GitHub (async)")
            game_data = await cls._async_fetch_game_data_from_github(game_data_url, expected_sha256)
        else:
            cls._LOGGER.debug("Using caller-provided game data")
        # Only passed when given, so a subclass whose __init__ predates max_workers still works unless the
        # caller asks for max_workers, which then raises the TypeError that __init__ raises.
        options = {} if max_workers is None else {"max_workers": max_workers}
        # Constructing raises no warnings, so building in a thread does not misattribute one; the
        # legacy backend warning is raised by the fetch above, on the caller's thread.
        return await asyncio.to_thread(cls, game_data=game_data, **options)

    async def aset_game_data(self, game_data: dict[str, Any]) -> None:
        """Set or replace the game data, building the tables in a worker thread.

        The async counterpart of :meth:`set_game_data`, with the same
        validation and errors: the new tables are built off the event loop and
        then replace the old ones in a single step. A calculation that has
        already started finishes with the game data it started with.

        The work runs on the calculator's own worker threads, so with a single
        worker it starts after the ``acalc_*`` calls already queued.

        Args:
            game_data: Game data payload containing unit, gear, CR, GP, relic,
                and mod set tables.

        Raises:
            SwgohComlinkValueError: A required table is missing or ``None``. The
                previously loaded game data is kept.
        """
        await self._run(None, self.set_game_data, game_data)

    @rejects_models
    async def acalc_char_stats(
        self,
        unit: WireUnit | dict[str, Any],
        datacron: dict[str, Any] | None = None,
        *,
        overcharge: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Run :meth:`calc_char_stats` on the calculator's worker threads.

        Concurrent ``acalc_*`` calls are queued (see the class docstring).
        Cancelling the awaiting task does not stop a calculation that has started.

        Args:
            unit: Character object in either normalized (`defId`) or raw game
                format (`definitionId`).
            datacron: Optional datacron object to apply, as in :meth:`calc_char_stats`.
            overcharge: Keyword-only. Optional Overcharge status to apply, as in
                :meth:`calc_char_stats`.

        Returns:
            The input unit with `stats` and `gp` keys added.
        """
        if overcharge is None:
            # Passed only when given, so a subclass overriding calc_char_stats without it keeps working.
            return await self._run(None, self.calc_char_stats, unit, datacron)
        return await self._run(None, self.calc_char_stats, unit, datacron, overcharge=overcharge)

    @rejects_models
    async def acalc_ship_stats(
        self, unit: WireUnit | dict[str, Any], crew_member: list[WireUnit] | list[dict[str, Any]]
    ) -> dict[str, Any]:
        """Run :meth:`calc_ship_stats` on the calculator's worker threads.

        Concurrent ``acalc_*`` calls are queued (see the class docstring).
        Cancelling the awaiting task does not stop a calculation that has started.

        Args:
            unit: Ship object in either normalized (`defId`) or raw game format.
            crew_member: Crew member list for the ship.

        Returns:
            The input unit with `stats` and `gp` keys added.
        """
        return await self._run(None, self.calc_ship_stats, unit, crew_member)

    @rejects_models
    async def acalc_roster_stats(
        self,
        units: Any,
        datacron: dict[str, Any] | None = None,
        *,
        overcharge: Iterable[Mapping[str, Any]] | None = None,
    ) -> Any:
        """Run :meth:`calc_roster_stats` on the calculator's worker threads.

        Concurrent ``acalc_*`` calls are queued (see the class docstring).
        Cancelling the awaiting task does not stop a calculation that has started.

        Args:
            units: Either a list of units or a legacy dict keyed by unit id.
            datacron: Optional datacron object to apply to every character, as
                in :meth:`calc_roster_stats`.
            overcharge: Keyword-only. Optional Overcharge statuses of the roster's
                units, as in :meth:`calc_roster_stats`.

        Returns:
            Input object with `stats` and `gp` fields added for each unit. Every
            unit keeps its `gp`, as in :meth:`calc_roster_stats`.
        """
        if overcharge is None:
            # Passed only when given, so a subclass overriding calc_roster_stats without it keeps working.
            return await self._run(None, self.calc_roster_stats, units, datacron)
        return await self._run(None, self.calc_roster_stats, units, datacron, overcharge=overcharge)

    @overload
    async def acalc_player_stats(
        self, players: WirePlayerProfile | dict[str, Any], datacron_id: str | None = None
    ) -> dict[str, Any]: ...

    @overload
    async def acalc_player_stats(
        self, players: list[WirePlayerProfile] | list[dict[str, Any]], datacron_id: str | None = None
    ) -> list[dict[str, Any]]: ...

    @rejects_models
    async def acalc_player_stats(
        self,
        players: WirePlayerProfile | dict[str, Any] | list[WirePlayerProfile] | list[dict[str, Any]],
        datacron_id: str | None = None,
    ) -> Any:
        """Run :meth:`calc_player_stats` on the calculator's worker threads.

        A list is calculated one player at a time, in order, so other queued
        ``acalc_*`` calls can run between its players, and cancelling the
        awaiting task stops it before the next player. Every player in the list
        uses the game data loaded when the call started, as with
        :meth:`calc_player_stats`. Concurrent ``acalc_*`` calls are queued (see
        the class docstring). Cancelling does not stop a player's calculation
        that has started. If a subclass overrides :meth:`calc_player_stats`, a
        list is passed to that override whole, in a single worker-thread call.

        Args:
            players: One player object, or a list of player objects, each with a `rosterUnit` element.
                What ``get_player()`` returns can be passed as it is.
            datacron_id: Optional id of a datacron in each player's own
                `datacron` collection, as in :meth:`calc_player_stats`.

        Returns:
            The input object with `stats` and `gp` fields added for each player's roster, typed as a plain
            dictionary as in :meth:`calc_player_stats`. The player's Era units get no `gp`, as there.

        Raises:
            RuntimeError: If a dict player is missing a 'rosterUnit' key.
            TypeError: If the input object is not a list or dict.
            KeyError: If `datacron_id` is given and a player has no `datacron`
                collection or does not own that datacron.
        """
        if not isinstance(players, list) or type(self).calc_player_stats is not StatCalc.calc_player_stats:
            return await self._run(None, self.calc_player_stats, players, datacron_id)

        self._require_game_data()
        self._LOGGER.debug("Calculating player stats")
        # Pin the game data for the whole list, as calc_player_stats does: each player's calculation runs
        # in this context, so it reads the game data loaded now even if set_game_data runs in between.
        context = contextvars.copy_context()
        active = _ACTIVE_CALL.get()
        context.run(_ACTIVE_CALL.set, active if active is not None and active[0] is self else (self, self._data))
        for player in players:
            await self._run(context, self._calc_player, player, datacron_id)
        return players

    @rejects_models
    async def acalc_era_stats(
        self, player: WirePlayerProfile | dict[str, Any], era_id: str | None = None
    ) -> list[dict[str, Any]]:
        """Run :meth:`calc_era_stats` on the calculator's worker threads.

        Concurrent ``acalc_*`` calls are queued (see the class docstring).
        Cancelling the awaiting task does not stop a calculation that has started.

        Args:
            player: A player object, as ``get_player()`` returns it. It is not modified.
            era_id: The Era to calculate, as in :meth:`calc_era_stats`.

        Returns:
            One normalized unit with `stats` per Era unit, as in :meth:`calc_era_stats`.
        """
        return await self._run(None, self.calc_era_stats, player, era_id)

    @classmethod
    async def _async_fetch_game_data_from_github(
        cls, url: str | None = None, expected_sha256: str | None = None
    ) -> dict[str, Any]:
        """Fetch game data from GitHub asynchronously using httpx2, parsing it in a worker thread."""
        _warn_legacy_backend()
        url = cls._DEFAULT_GAMEDATA_URL if url is None else url
        with_era_tables = cls._fetches_era_tables(url, expected_sha256)
        try:
            cls._LOGGER.info("Fetching game data from %s", url)
            async with httpx.AsyncClient(follow_redirects=True, timeout=_GAMEDATA_TIMEOUT) as client:
                download = await cls._async_download(client, url, expected_sha256)
                payload = await asyncio.to_thread(download.parse)
                era_tables = await cls._async_fetch_era_tables(client) if with_era_tables else {}
        except SwgohComlinkValueError:
            raise
        except Exception as exc:
            cls._LOGGER.exception("Failed to fetch game data from %s", url)
            raise RuntimeError(f"Unable to retrieve game data from {url}") from exc

        return {**era_tables, **cls._normalize_game_data_payload(payload)}

    @staticmethod
    async def _async_download(
        client: httpx.AsyncClient, url: str, expected_sha256: str | None = None
    ) -> _GameDataDownload:
        """Download *url* within the size cap, without parsing it."""
        download = _GameDataDownload(url, expected_sha256)
        async with client.stream("GET", url) as response:
            response.raise_for_status()
            async for chunk in response.aiter_bytes():
                download.feed(chunk)
        return download

    @classmethod
    async def _async_fetch_era_tables(cls, client: httpx.AsyncClient) -> dict[str, Any]:
        """Download and build the Era and Overcharge tables, or return none of them if that fails."""
        try:
            downloads = {
                name: await cls._async_download(client, url) for name, url in cls._era_collection_urls().items()
            }
            return await asyncio.to_thread(_era_tables, downloads)
        except Exception as exc:
            cls._warn_no_era_tables(exc)
            return {}
