# coding=utf-8
"""
Opt-in retry and pacing policy for the SwgohComlink clients.
"""

from __future__ import annotations

import asyncio
import logging
import math
import random
import threading
import time
from collections import OrderedDict
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field

from .exceptions import (
    SwgohComlinkConnectionError,
    SwgohComlinkHTTPError,
    SwgohComlinkRateLimitError,
    SwgohComlinkTransportError,
    SwgohComlinkTypeError,
    SwgohComlinkUnavailableError,
    SwgohComlinkValueError,
)

__all__ = ["RetryPolicy", "DEFAULT_BACKOFF"]

#: Waits, in seconds, before each successive retry when the server gives no
#: ``Retry-After``. Sized for the game's rate refusal, which needs a pause of
#: several seconds before the same call is accepted again.
DEFAULT_BACKOFF: tuple[float, ...] = (5.0, 10.0, 20.0, 40.0)

# Indirections over sleeping, the monotonic clock and the jitter source so tests
# can record waits instead of sitting them out. The clients look these up at call time.
_sleep: Callable[[float], None] = time.sleep
_async_sleep: Callable[[float], Awaitable[None]] = asyncio.sleep
_clock: Callable[[], float] = time.monotonic
_random: Callable[[], float] = random.random


@dataclass(frozen=True)
class RetryPolicy:
    """How a client retries refused calls and paces calls to the same endpoint.

    Pass an instance as the ``retry`` keyword argument of ``SwgohComlink`` or
    ``SwgohComlinkAsync``. Without one (the default) the clients make exactly
    one attempt per call and never wait.

    Only failures that mean the call was not carried out are retried: rate refusals
    (:class:`~swgoh_comlink.exceptions.SwgohComlinkRateLimitError`), HTTP 503
    (:class:`~swgoh_comlink.exceptions.SwgohComlinkUnavailableError`) and, when
    ``retry_connect_errors`` is set, failures to connect
    (:class:`~swgoh_comlink.exceptions.SwgohComlinkConnectionError`). Client errors,
    other server errors and every other transport failure are raised at once. A
    timeout or broken connection after the request was sent is never retried,
    because the service may already have acted on it.

    The game limits how fast each endpoint may be called, and refuses with
    ``Rate exceeded!`` at roughly 15 calls a second to one endpoint. A
    ``min_interval`` of 0.4 s keeps a burst to one endpoint well under that.

    A rate refusal also holds back the endpoint it came from: until the retry wait
    has passed, no call to that endpoint starts on the client, so concurrent
    callers back off together instead of adding to the refusal. Each retry then
    waits a random extra of up to ``jitter`` times its wait, so callers refused
    together do not all retry at the same moment.

    Attributes:
        attempts: Total attempts per call, including the first. ``1`` disables
            retrying while keeping pacing. [Default: 5]
        backoff: Seconds to wait before each retry when the response has no usable
            ``Retry-After``; the last value repeats once the schedule runs out. An
            empty schedule retries at once, without waiting.
            [Default: (5.0, 10.0, 20.0, 40.0)]
        respect_retry_after: Wait for the server's ``Retry-After`` instead of the
            backoff value when the header is present. [Default: True]
        max_retry_after: Upper bound, in seconds, on a ``Retry-After`` wait.
            [Default: 60.0]
        retry_rate_limited: Retry rate refusals. [Default: True]
        retry_unavailable: Retry HTTP 503 responses. [Default: True]
        min_interval: Minimum seconds between the starts of two calls to the same
            endpoint on one client, across threads or tasks. ``0`` disables
            pacing. [Default: 0.0]
        unpaced_endpoints: Endpoint names (such as ``"player"``) exempt from
            ``min_interval`` and from being held back after a rate refusal.
            [Default: empty]
        jitter: Largest random extra added to a retry wait, as a fraction of that
            wait: ``0.2`` turns a 5 s wait into 5 to 6 s. Extra time only, so a retry
            never starts before the backoff or ``Retry-After`` wait. ``0``
            disables it. [Default: 0.2]
        retry_connect_errors: Retry failures to connect, including connect timeouts and
            timeouts waiting for a pooled connection, using the ``backoff`` schedule
            and ``attempts`` limit. Such a failure never holds back the endpoint.
            [Default: False]

    Raises:
        SwgohComlinkValueError: If a numeric field is negative, non-finite, or
            ``attempts`` is less than 1.
        SwgohComlinkTypeError: If ``attempts`` is not an integer, a numeric field is
            not an int or float (``bool`` included), ``backoff`` or
            ``unpaced_endpoints`` is a string or not iterable, or an endpoint name
            is not a string.

    Examples:
        Retry rate refusals and 503s, and space calls to one endpoint 0.4 s apart:

        >>> from swgoh_comlink import SwgohComlink, RetryPolicy
        >>> comlink = SwgohComlink(retry=RetryPolicy(min_interval=0.4))  # doctest: +SKIP
    """

    attempts: int = 5
    backoff: tuple[float, ...] = DEFAULT_BACKOFF
    respect_retry_after: bool = True
    max_retry_after: float = 60.0
    retry_rate_limited: bool = True
    retry_unavailable: bool = True
    min_interval: float = 0.0
    unpaced_endpoints: frozenset[str] = field(default_factory=frozenset)
    jitter: float = 0.2
    retry_connect_errors: bool = False

    def __post_init__(self) -> None:
        if isinstance(self.attempts, bool) or not isinstance(self.attempts, int):
            raise SwgohComlinkTypeError(f"RetryPolicy.attempts must be an int, got {type(self.attempts).__name__}.")
        if self.attempts < 1:
            raise SwgohComlinkValueError("RetryPolicy.attempts must be at least 1.")
        # A str is iterable, so it would otherwise turn into a sequence of characters.
        if isinstance(self.backoff, (str, bytes)):
            raise SwgohComlinkTypeError("RetryPolicy.backoff must be a sequence of numbers, not a string.")
        if isinstance(self.unpaced_endpoints, (str, bytes)):
            raise SwgohComlinkTypeError("RetryPolicy.unpaced_endpoints must be a collection of names, not a string.")
        # Normalise list or set inputs so the frozen policy stays hashable.
        try:
            object.__setattr__(self, "backoff", tuple(self.backoff))
            object.__setattr__(self, "unpaced_endpoints", frozenset(self.unpaced_endpoints))
        except TypeError as exc:
            raise SwgohComlinkTypeError(
                "RetryPolicy.backoff and RetryPolicy.unpaced_endpoints must be iterable."
            ) from exc
        if not all(isinstance(name, str) for name in self.unpaced_endpoints):
            raise SwgohComlinkTypeError("RetryPolicy.unpaced_endpoints must contain only str endpoint names.")
        for name, value in (
            *(("backoff", wait) for wait in self.backoff),
            ("max_retry_after", self.max_retry_after),
            ("min_interval", self.min_interval),
            ("jitter", self.jitter),
        ):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise SwgohComlinkTypeError(f"RetryPolicy.{name} must be an int or float, got {type(value).__name__}.")
            if not (math.isfinite(value) and value >= 0):
                raise SwgohComlinkValueError(f"RetryPolicy.{name} must be a finite, non-negative number of seconds.")

    def retry_delay(self, error: SwgohComlinkHTTPError | SwgohComlinkTransportError, attempt: int) -> float | None:
        """Return how long to wait before retrying a failed attempt, or ``None`` to give up.

        Args:
            error: The exception raised by the attempt that failed: an HTTP error or a transport error.
                Only a :class:`~swgoh_comlink.exceptions.SwgohComlinkConnectionError` is retryable among
                transport errors, and only when ``retry_connect_errors`` is set.
            attempt: The 1-based number of the attempt that failed.

        Returns:
            Seconds to wait before the next attempt, or ``None`` when the error is
            not retryable or no attempts remain.

        Examples:
            >>> import httpx2
            >>> from swgoh_comlink.exceptions import SwgohComlinkHTTPError
            >>> error = SwgohComlinkHTTPError.from_response(httpx2.Response(429))
            >>> RetryPolicy().retry_delay(error, attempt=1)
            5.0
            >>> RetryPolicy(attempts=1).retry_delay(error, attempt=1) is None
            True
        """
        if attempt >= self.attempts:
            return None
        if isinstance(error, SwgohComlinkTransportError):
            # A failure to connect carries no Retry-After; any later transport failure may have reached the
            # service, so it is never retried.
            retryable = self.retry_connect_errors and isinstance(error, SwgohComlinkConnectionError)
            return self._backoff_delay(attempt) if retryable else None
        retryable = (self.retry_rate_limited and isinstance(error, SwgohComlinkRateLimitError)) or (
            self.retry_unavailable and isinstance(error, SwgohComlinkUnavailableError)
        )
        if not retryable:
            return None
        if self.respect_retry_after and error.retry_after is not None:
            return min(error.retry_after, self.max_retry_after)
        return self._backoff_delay(attempt)

    def _backoff_delay(self, attempt: int) -> float:
        """The ``backoff`` wait after attempt number *attempt*; the last value repeats, an empty schedule is 0."""
        if not self.backoff:
            return 0.0
        return self.backoff[min(attempt, len(self.backoff)) - 1]

    def jitter_extra(self, delay: float) -> float:
        """Return a random extra, from 0 up to ``jitter * delay`` seconds, to add to a retry wait."""
        return delay * self.jitter * _random()


class _Pacer:
    """Reserves start times so calls to one endpoint begin ``interval`` seconds apart.

    The slot is reserved under a lock before the caller waits, so concurrent
    callers queue behind one another rather than beside. No await happens while
    the lock is held, which makes the same pacer safe for threads and tasks.

    Each key keeps the start times still spacing out the next call, so a caller
    that abandons its slot removes exactly that slot, wherever it sits in the
    queue. A key can also be held back until a given time, after a rate refusal.
    """

    def __init__(self, interval: float, unpaced: frozenset[str]) -> None:
        self._interval = interval
        self._unpaced = unpaced
        self._slots: dict[str, OrderedDict[object, float]] = {}
        self._held: dict[str, float] = {}
        self._lock = threading.Lock()

    def reserve(self, key: str, endpoint: str) -> float:
        """Take the next slot for *key* and return how long to wait for it."""
        return self.reserve_slot(key, endpoint)[0]

    def reserve_slot(self, key: str, endpoint: str) -> tuple[float, Callable[[], None]]:
        """Take the next slot for *key*; return the wait and a callable that gives the slot back.

        The slot starts after any hold on *key* and ``interval`` after the latest
        slot still taken. Call the returned callable when the caller abandons the
        slot before using it, such as a task cancelled while it waits: the slot is
        removed, and later callers queue after the slots that remain. Callers
        already waiting keep their start times.
        """
        if endpoint in self._unpaced:
            return 0.0, _no_release
        with self._lock:
            now = _clock()
            due = now
            held = self._held.get(key)
            if held is not None:
                if held > now:
                    due = held
                else:
                    del self._held[key]
            if self._interval <= 0:
                return due - now, _no_release
            # Deadlines are inserted in order. Prune only the expired prefix;
            # each slot is visited at most once during cleanup. Tokens permit
            # constant-time cancellation anywhere in the queue.
            slots = self._slots.setdefault(key, OrderedDict())
            while slots and next(iter(slots.values())) + self._interval <= now:
                slots.popitem(last=False)
            if slots:
                due = max(due, next(reversed(slots.values())) + self._interval)
            token = object()
            slots[token] = due
            wait = due - now

        def release() -> None:
            with self._lock:
                slots.pop(token, None)

        return wait, release

    def held_after(self, key: str, endpoint: str, deadline: float) -> bool:
        """Whether a hold was extended beyond a caller's scheduled admission."""
        if endpoint in self._unpaced:
            return False
        with self._lock:
            return self._held.get(key, deadline) > max(deadline, _clock())

    def hold(self, key: str, endpoint: str, seconds: float) -> bool:
        """Hold back calls to *key* for *seconds* from now; return whether a hold applies.

        An existing hold that ends later is kept. Unpaced endpoints are never held,
        and ``False`` tells the caller to wait out the delay itself.
        """
        if endpoint in self._unpaced:
            return False
        if seconds > 0:
            with self._lock:
                until = _clock() + seconds
                if until > self._held.get(key, until - 1):
                    self._held[key] = until
        return True


def _no_release() -> None:
    """Release callable for a call that reserved no slot."""


@dataclass(frozen=True, slots=True)
class _RetryStep:
    """What to do after a retryable failure: wait *delay* seconds, holding back the endpoint when *hold* is set."""

    delay: float
    hold: bool


def _retry_step(
    policy: RetryPolicy, error: SwgohComlinkHTTPError | SwgohComlinkTransportError, attempt: int
) -> _RetryStep | None:
    """Decide whether attempt number *attempt*, which failed with *error*, is retried.

    Returns ``None`` to give up. A rate refusal asks for a hold on its endpoint, so concurrent callers back
    off together; any other retryable error, a failure to connect included, is waited out by the failed
    caller alone.
    """
    delay = policy.retry_delay(error, attempt)
    if delay is None:
        return None
    return _RetryStep(delay, isinstance(error, SwgohComlinkRateLimitError))


class _Admission:
    """Sans-I/O admission of one attempt to an endpoint: the waits the caller sleeps before it sends.

    The caller sleeps each wait :meth:`next_wait` returns and sends once it returns ``None``. If the sleep
    is abandoned (an exception, or cancellation of an async task), the caller calls :meth:`abandon` to
    give the reserved slot back. After each wait, a rate hold that was extended past the caller's slot
    while it slept sends it back into the queue for a new slot.

    Args:
        endpoint: The endpoint, for the debug log.
        extra: A retry wait carried from the previous attempt, added to the first slot only.
        reserve: Reserves the next slot; returns its wait and a callable that gives it back.
        held_after: Whether a hold on the endpoint now ends after the given deadline.
        log: Logger for the ``Pacing ...`` debug message.
    """

    __slots__ = ("_deadline", "_endpoint", "_held_after", "_log", "_release", "_reserve", "_wait")

    def __init__(
        self,
        endpoint: str,
        extra: float,
        reserve: Callable[[], tuple[float, Callable[[], None]]],
        held_after: Callable[[float], bool],
        log: logging.Logger,
    ) -> None:
        self._endpoint = endpoint
        self._reserve = reserve
        self._held_after = held_after
        self._log = log
        wait, self._release = reserve()
        self._wait = wait + extra
        self._deadline: float | None = None

    def next_wait(self) -> float | None:
        """Return the next number of seconds to sleep, or ``None`` when the attempt may be sent now."""
        while True:
            if self._deadline is not None:
                if not self._held_after(self._deadline):
                    return None
                # A refusal arrived while this caller slept. Requeue behind the
                # current hold, preserving spacing with other delayed callers.
                self._release()
                self._wait, self._release = self._reserve()
            self._deadline = _clock() + self._wait
            if self._wait > 0:
                self._log.debug("Pacing %s for %.2fs", self._endpoint, self._wait)
                return self._wait

    def abandon(self) -> None:
        """Give back the slot this admission holds, when the caller stops waiting for it."""
        self._release()
