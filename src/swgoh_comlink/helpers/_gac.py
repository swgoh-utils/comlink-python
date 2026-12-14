# coding=utf-8
"""GAC (Grand Arena Championships) helper functions."""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable, Coroutine, Mapping, Sequence
from typing import TYPE_CHECKING, Any, overload

from ..exceptions import SwgohComlinkValueError
from ._constants import Constants
from ._utils import _client_kind, get_function_name
from ._wire import parse_enum

if TYPE_CHECKING:
    from swgoh_comlink import SwgohComlink, SwgohComlinkAsync

logger = logging.getLogger(__name__)

_DEFAULT_INITIAL_STEP = 1024
_DEFAULT_BATCH_SIZE = 50
# Widest sliding window of the limited async scan. Brackets are started in ascending order, so when the scan runs past
# the last bracket, at most about this many requests are wasted.
_SLOW_START_MAX_WIDTH = 12

Leagues: tuple[str, ...] = tuple(Constants.LEAGUES.keys())

# The GameEventType member of a Grand Arena event. The type arrives as the number or, with enums=True, as the name.
_GAC_EVENT_TYPES = {"TERRITORY_TOURNAMENT_EVENT": 10}


def _is_gac_event(event: Any) -> bool:
    """Whether a ``gameEvent`` entry is a Grand Arena event; an entry with no readable ``type`` is not."""
    return (
        isinstance(event, dict)
        and parse_enum(event.get("type"), _GAC_EVENT_TYPES, enum_name="GameEventType") is not None
    )


# ── Boundary probing helpers ──────────────────────────────────────────


def _find_bracket_boundary(probe_fn: Callable[[int], bool], initial_step: int = _DEFAULT_INITIAL_STEP) -> int:
    """Find the last non-empty bracket index using exponential probing + binary search.

    Args:
        probe_fn: Callable that accepts a bracket index and returns True if non-empty.
        initial_step: Starting probe index for the exponential phase.

    Returns:
        Index of the last non-empty bracket, or -1 if bracket 0 is empty.

    """
    if not probe_fn(0):
        return -1

    # Exponential phase: find an upper bound where probe returns False
    lo = 0
    hi = initial_step
    while probe_fn(hi):
        lo = hi
        hi *= 2

    # Binary search phase: narrow [lo, hi) to find exact boundary
    while lo < hi - 1:
        mid = (lo + hi) // 2
        if probe_fn(mid):
            lo = mid
        else:
            hi = mid

    return lo


async def _async_find_bracket_boundary(
    probe_fn: Callable[[int], Any], initial_step: int = _DEFAULT_INITIAL_STEP
) -> int:
    """Async version of :func:`_find_bracket_boundary`.

    Args:
        probe_fn: Async callable that accepts a bracket index and returns True if non-empty.
        initial_step: Starting probe index for the exponential phase.

    Returns:
        Index of the last non-empty bracket, or -1 if bracket 0 is empty.

    """
    if not await probe_fn(0):
        return -1

    lo = 0
    hi = initial_step
    while await probe_fn(hi):
        lo = hi
        hi *= 2

    while lo < hi - 1:
        mid = (lo + hi) // 2
        if await probe_fn(mid):
            lo = mid
        else:
            hi = mid

    return lo


# ── Pure conversion helpers ───────────────────────────────────────────


def convert_league_to_int(league: str) -> int | None:
    """Convert GAC leagues to integer

    Args:
        league (str): GAC league name

    Returns:
        GAC league identifier as used in game data

    """
    if not isinstance(league, str) or not league:
        err_msg = f"{get_function_name()}: The 'league' argument is required."
        raise SwgohComlinkValueError(err_msg)

    return Constants.LEAGUES.get(league.lower())


def convert_divisions_to_int(division: int | str) -> int | None:
    """Convert GAC divisions to integer

    Args:
        division: GAC division ID as seen in game

    Returns:
        GAC division identifier as used within game data

    """
    if not isinstance(division, (str, int)) or (isinstance(division, str) and not division):
        err_msg = f"{get_function_name()}: The 'division' argument is required."
        raise SwgohComlinkValueError(err_msg)

    key = str(division) if isinstance(division, int) else division
    return Constants.DIVISIONS.get(key)


# ── Event helpers ─────────────────────────────────────────────────────


@overload
def get_current_gac_event(comlink: SwgohComlink) -> dict[str, Any]: ...
@overload
def get_current_gac_event(comlink: SwgohComlinkAsync) -> Coroutine[Any, Any, dict[str, Any]]: ...
def get_current_gac_event(comlink: Any) -> dict[str, Any] | Coroutine[Any, Any, dict[str, Any]]:
    """Return the event object for the current gac season

    Args:
        comlink: Instance of SwgohComlink. An instance of SwgohComlinkAsync is also accepted, in which case
            the result of :func:`async_get_current_gac_event` is returned for the caller to await.

    Returns:
        Current GAC event object, or an awaitable of it when ``comlink`` is a SwgohComlinkAsync

    Raises:
        SwgohComlinkValueError: If no active GAC event is found

    """
    kind = _client_kind(comlink)
    if kind == "async":
        return async_get_current_gac_event(comlink)
    if kind != "sync":
        err_str = f"{get_function_name()}: comlink instance must be provided."
        raise SwgohComlinkValueError(err_str)

    current_events = comlink.get_events()

    gac_events: list[dict[str, Any]] = [event for event in current_events.get("gameEvent", []) if _is_gac_event(event)]
    if not gac_events:
        raise SwgohComlinkValueError(f"{get_function_name()}: No active GAC event found.")
    return gac_events[0]


async def async_get_current_gac_event(comlink: Any) -> dict[str, Any]:
    """Return the event object for the current gac season (async version).

    Args:
        comlink: Instance of SwgohComlinkAsync

    Returns:
        Current GAC event object

    Raises:
        SwgohComlinkValueError: If no active GAC event is found

    """
    if _client_kind(comlink) != "async":
        err_str = f"{get_function_name()}: async comlink instance must be provided."
        raise SwgohComlinkValueError(err_str)

    current_events = await comlink.get_events()

    gac_events: list[dict[str, Any]] = [event for event in current_events.get("gameEvent", []) if _is_gac_event(event)]
    if not gac_events:
        raise SwgohComlinkValueError(f"{get_function_name()}: No active GAC event found.")
    return gac_events[0]


# ── Bracket scanning ─────────────────────────────────────────────────


def _warn_if_unknown_league(league: str) -> None:
    """Log one warning when *league* is not a known league name; the name is still used as given."""
    if league.lower() not in Constants.LEAGUES:
        logger.warning(
            "GAC league %r is not a known league name (known names: %s). The name is sent as given, so an empty "
            "result may mean the name is wrong.",
            league,
            ", ".join(Leagues),
        )


def _event_instance(current_gac_event: Mapping[str, Any]) -> str:
    """The ``<event id>:<instance id>`` that names the running season in a leaderboard request."""
    event_id = current_gac_event.get("id")
    instances = current_gac_event.get("instance")
    first = instances[0] if isinstance(instances, list) and instances else None
    instance_id = first.get("id") if isinstance(first, dict) else None
    if not event_id or not instance_id:
        missing = "id" if not event_id else "instance with an id"
        raise SwgohComlinkValueError(f"The current GAC event has no {missing}, so its brackets cannot be requested.")
    return f"{event_id}:{instance_id}"


async def _fetch_window(
    fetch: Callable[[int], Coroutine[Any, Any, list[Any]]],
    indices: Sequence[int],
    *,
    stop_at_empty: bool = True,
    width: int = _DEFAULT_BATCH_SIZE,
) -> dict[int, list[Any]]:
    """Fetch *indices* with at most ``width`` (at most ``_DEFAULT_BATCH_SIZE``) requests in flight, each starting as a slot frees.

    Indices are handed out in ascending order. With ``stop_at_empty``, once a worker sees an empty bracket no higher
    index is started, because brackets are contiguous and everything above it would be empty too. When a request
    fails, the other workers are cancelled and awaited before the original exception propagates.
    """
    results: dict[int, list[Any]] = {}
    pending = iter(indices)
    first_empty: int | None = None

    async def worker() -> None:
        nonlocal first_empty
        for index in pending:
            if stop_at_empty and first_empty is not None and index > first_empty:
                return
            players = await fetch(index)
            results[index] = players
            if not players and (first_empty is None or index < first_empty):
                first_empty = index

    workers = [asyncio.ensure_future(worker()) for _ in range(min(width, _DEFAULT_BATCH_SIZE, len(indices)))]
    try:
        await asyncio.gather(*workers)
    except (Exception, asyncio.CancelledError):
        for task in workers:
            task.cancel()
        await asyncio.gather(*workers, return_exceptions=True)
        raise
    return results


@overload
def get_gac_brackets(comlink: SwgohComlink, league: str, limit: int = 0) -> dict[int, Any]: ...
@overload
def get_gac_brackets(
    comlink: SwgohComlinkAsync, league: str, limit: int = 0
) -> Coroutine[Any, Any, dict[int, Any]]: ...
def get_gac_brackets(comlink: Any, league: str, limit: int = 0) -> dict[int, Any] | Coroutine[Any, Any, dict[int, Any]]:
    """Scan currently running GAC brackets for the requested league.

    With ``limit`` set, the scan skips the boundary search and stops at the first empty bracket or once
    ``limit`` brackets are collected, so ``limit=n`` costs at most ``n`` requests and ``limit=1`` costs one.
    A sync client requests brackets one at a time from index 0; an async client does so concurrently (see
    :func:`async_get_gac_brackets`). With no limit, exponential probing with binary search finds the last non-empty
    bracket, and only the brackets below it that the search did not already fetch are requested. Each
    bracket is requested once per call.

    A ``league`` that is not one of the known names (``Constants.LEAGUES``, compared ignoring case) is
    logged as a warning, since an empty result may mean the name is wrong. The name is still sent as given.

    Args:
        comlink: Instance of SwgohComlink. An instance of SwgohComlinkAsync is also accepted, in which case
            the result of :func:`async_get_gac_brackets` is returned for the caller to await.
        league: League to scan
        limit: Maximum number of brackets to return. 0 means no limit.

    Returns:
        Dictionary mapping bracket index to player list. When ``comlink`` is a SwgohComlinkAsync, an
        awaitable of that result.

    Raises:
        SwgohComlinkValueError: If ``comlink`` or ``league`` is invalid, no GAC event is running, or the running event
            carries no id or instance to request its brackets by.

    """
    kind = _client_kind(comlink)
    if kind == "async":
        return async_get_gac_brackets(comlink, league=league, limit=limit)
    if kind != "sync":
        err_msg = f"{get_function_name()}: Invalid comlink instance."
        raise SwgohComlinkValueError(err_msg)

    if not isinstance(league, str):
        err_msg = f"{get_function_name()}: 'league' type <str> argument is required."
        raise SwgohComlinkValueError(err_msg)

    _warn_if_unknown_league(league)
    event_instance = _event_instance(get_current_gac_event(comlink))
    fetched: dict[int, list[Any]] = {}

    def _fetch(index: int) -> list[Any]:
        group_id = f"{event_instance}:{league}:{index}"
        result = comlink.get_gac_leaderboard(leaderboard_type=4, event_instance_id=event_instance, group_id=group_id)
        # A bracket past the last one has no players; a service may send that as no list at all.
        fetched[index] = result.get("player") or []
        return fetched[index]

    if limit > 0:
        brackets: dict[int, Any] = {}
        for index in range(limit):
            players = _fetch(index)
            if not players:
                break
            brackets[index] = players
        return brackets

    last_bracket = _find_bracket_boundary(lambda index: len(_fetch(index)) > 0)
    return {index: fetched[index] if index in fetched else _fetch(index) for index in range(last_bracket + 1)}


async def async_get_gac_brackets(comlink: Any, league: str, limit: int = 0) -> dict[int, Any]:
    """Scan currently running GAC brackets for the requested league (async version).

    Brackets are fetched concurrently through a sliding window: a new request starts as soon as one in
    flight finishes. If one request fails, the others are cancelled and the original exception is raised.
    Each bracket is requested once per call.

    With no limit, exponential probing with binary search finds the last non-empty bracket, and the brackets
    below it that the search did not already fetch are requested with at most ``_DEFAULT_BATCH_SIZE``
    requests in flight.

    With ``limit`` set, there is no boundary search. Bracket 0 is requested first, so an empty league costs
    one request. The rest are requested in phases of 1, 2, 4, ... brackets (a slow start), and the scan stops
    after the first phase that contains an empty bracket. Each phase finishes before the next one starts,
    and within a phase at most 12 requests are in flight. That keeps the requests wasted past the last
    bracket to about 12, at the price of a limited scan of a large league taking longer than one with a full
    window would. The contiguous non-empty run from 0 is kept. No index at or above ``limit`` is requested,
    so ``limit=n`` on a league with at least ``n`` brackets costs exactly ``n`` requests.

    A ``league`` that is not one of the known names (``Constants.LEAGUES``, compared ignoring case) is
    logged as a warning, since an empty result may mean the name is wrong. The name is still sent as given.

    Args:
        comlink: Instance of SwgohComlinkAsync
        league: League to scan
        limit: Maximum number of brackets to return. 0 means no limit.

    Returns:
        Dictionary mapping bracket index to player list.

    Raises:
        SwgohComlinkValueError: If ``comlink`` or ``league`` is invalid, no GAC event is running, or the running event
            carries no id or instance to request its brackets by.

    """
    if _client_kind(comlink) != "async":
        err_msg = f"{get_function_name()}: Invalid comlink instance."
        raise SwgohComlinkValueError(err_msg)

    if not isinstance(league, str):
        err_msg = f"{get_function_name()}: 'league' type <str> argument is required."
        raise SwgohComlinkValueError(err_msg)

    _warn_if_unknown_league(league)
    event_instance = _event_instance(await async_get_current_gac_event(comlink))
    fetched: dict[int, list[Any]] = {}

    async def _fetch(index: int) -> list[Any]:
        group_id = f"{event_instance}:{league}:{index}"
        result = await comlink.get_gac_leaderboard(
            leaderboard_type=4, event_instance_id=event_instance, group_id=group_id
        )
        # A bracket past the last one has no players; a service may send that as no list at all.
        fetched[index] = result.get("player") or []
        return fetched[index]

    if limit > 0:
        # Bracket 0 goes alone: an empty league (or a misspelt name) then costs one request, not a window of them.
        if await _fetch(0):
            # Slow start: phases of 1, 2, 4, ... brackets, each run a quarter as wide as it is long, up to
            # _SLOW_START_MAX_WIDTH. Running past the last bracket then wastes about that many requests, not a window.
            start, size = 1, 1
            while start < limit:
                stop = min(start + size, limit)
                await _fetch_window(_fetch, range(start, stop), width=min(max(1, size // 4), _SLOW_START_MAX_WIDTH))
                if any(not fetched[index] for index in range(start, stop) if index in fetched):
                    break
                start, size = stop, size * 2
        end = next((index for index in range(limit) if not fetched.get(index)), limit)
        return {index: fetched[index] for index in range(end)}

    async def _probe(index: int) -> bool:
        return len(await _fetch(index)) > 0

    last_bracket = await _async_find_bracket_boundary(_probe)
    await _fetch_window(
        _fetch, [index for index in range(last_bracket + 1) if index not in fetched], stop_at_empty=False
    )
    return {index: fetched[index] for index in range(last_bracket + 1)}


# ── Bracket search ────────────────────────────────────────────────────


def search_gac_brackets(gac_brackets: dict[int, Any], player_name: str) -> dict[str, Any]:
    """Search the provided gac brackets data for a specific player

    Args:
        gac_brackets (dict): GAC bracket data to search
        player_name (str): Player name to search for

    Returns:
        dict: GAC bracket and player information or empty if no match is found

    """
    match_data: dict[str, Any] = {}
    for bracket in gac_brackets:
        for player in gac_brackets[bracket]:
            if player_name.lower() == player["name"].lower():
                match_data = {"player": player, "bracket": bracket}
    return match_data
