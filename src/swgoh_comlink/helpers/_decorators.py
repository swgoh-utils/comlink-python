# coding=utf-8
"""Decorators for timing and debug logging."""

from __future__ import annotations

import inspect
import logging
import time
from collections.abc import Awaitable, Callable
from functools import wraps
from typing import Any, ParamSpec, TypeVar, cast

logger = logging.getLogger(__name__)

# Upper bound on the characters of a function result written to the log by ``func_debug_logger``.
_MAX_LOGGED_RESULT_CHARS = 2000

P = ParamSpec("P")
R = TypeVar("R")


def _truncate_result(result: object) -> str:
    """Return ``str(result)`` bounded to ``_MAX_LOGGED_RESULT_CHARS``, noting the full length when it was cut."""
    text = str(result)
    if len(text) <= _MAX_LOGGED_RESULT_CHARS:
        return text
    return f"{text[:_MAX_LOGGED_RESULT_CHARS]}... [truncated, {len(text)} chars total]"


def func_timer(func: Callable[P, R]) -> Callable[P, R]:
    """Decorator to record total execution time of a function to the configured logger using level DEBUG.

    The signature and return type of the decorated function are preserved. A coroutine function is
    timed across its ``await``, not just the creation of the coroutine object.
    """

    func_name = getattr(func, "__name__", repr(func))

    if inspect.iscoroutinefunction(func):
        async_func = cast("Callable[P, Awaitable[Any]]", func)

        @wraps(func)
        async def async_wrap(*args: P.args, **kw: P.kwargs) -> Any:
            """Async wrapper function"""
            start = time.perf_counter()
            result = await async_func(*args, **kw)
            elapsed = time.perf_counter() - start
            logger.debug("%s executed in %.4fs", func_name, elapsed)
            return result

        return cast("Callable[P, R]", async_wrap)

    @wraps(func)
    def wrap(*args: P.args, **kw: P.kwargs) -> R:
        """Wrapper function"""
        start = time.perf_counter()
        result = func(*args, **kw)
        elapsed = time.perf_counter() - start
        logger.debug("%s executed in %.4fs", func_name, elapsed)
        return result

    return wrap


def func_debug_logger(func: Callable[P, R]) -> Callable[P, R]:
    """Decorator for applying DEBUG logging to a function.

    Sensitive keyword arguments (``secret_key``, ``access_key``) are
    automatically masked before being written to the log. Nothing is formatted
    unless DEBUG logging is enabled, and the logged result is bounded to a fixed length.
    The signature and return type of the decorated function are preserved, and a coroutine
    function has its awaited result logged rather than the coroutine object.
    """
    # Imported lazily: ``_base`` imports ``helpers``, so a module-level import here would be circular.
    from .._base import _SENSITIVE_KEYS

    func_name = getattr(func, "__name__", repr(func))

    def _sanitize_kwargs(kw: dict[str, Any]) -> dict[str, Any]:
        """Return a shallow copy with sensitive values masked."""
        return {k: ("***" if k in _SENSITIVE_KEYS else v) for k, v in kw.items()}

    if inspect.iscoroutinefunction(func):
        async_func = cast("Callable[P, Awaitable[Any]]", func)

        @wraps(func)
        async def async_wrap(*args: P.args, **kw: P.kwargs) -> Any:
            """Async wrapper function"""
            if not logger.isEnabledFor(logging.DEBUG):
                return await async_func(*args, **kw)
            logger.debug("%s called with args: %s and kwargs: %s", func_name, args, _sanitize_kwargs(kw))
            result = await async_func(*args, **kw)
            logger.debug("%s Result: %s", func_name, _truncate_result(result))
            return result

        return cast("Callable[P, R]", async_wrap)

    @wraps(func)
    def wrap(*args: P.args, **kw: P.kwargs) -> R:
        """Wrapper function"""
        if not logger.isEnabledFor(logging.DEBUG):
            return func(*args, **kw)
        logger.debug("%s called with args: %s and kwargs: %s", func_name, args, _sanitize_kwargs(kw))
        result = func(*args, **kw)
        logger.debug("%s Result: %s", func_name, _truncate_result(result))
        return result

    return wrap
