# coding=utf-8
"""Tests for the per-call overhead of ``get_function_name`` and the ``func_timer``/``func_debug_logger`` decorators."""

from __future__ import annotations

import asyncio
import inspect
import logging
from collections.abc import Callable
from typing import Any

import pytest

from swgoh_comlink.helpers import _decorators, func_debug_logger, func_timer, get_function_name

DECORATORS_LOGGER = "swgoh_comlink.helpers._decorators"

# ── get_function_name ───────────────────────────────────────────────────


def _plain_function() -> str:
    return get_function_name()


class _Holder:
    def method(self) -> str:
        return get_function_name()

    @classmethod
    def class_method(cls) -> str:
        return get_function_name()

    @staticmethod
    def static_method() -> str:
        return get_function_name()


def _outer() -> str:
    def inner() -> str:
        return get_function_name()

    return inner()


async def _coroutine() -> str:
    return get_function_name()


MODULE_LEVEL_NAME = get_function_name()


@pytest.mark.parametrize(
    ("caller", "expected"),
    [
        pytest.param(_plain_function, "_plain_function()", id="plain-function"),
        pytest.param(_Holder().method, "method()", id="method"),
        pytest.param(_Holder.class_method, "class_method()", id="classmethod"),
        pytest.param(_Holder.static_method, "static_method()", id="staticmethod"),
        pytest.param(_outer, "inner()", id="nested-function"),
        pytest.param(lambda: get_function_name(), "<lambda>()", id="lambda"),
        pytest.param(lambda: MODULE_LEVEL_NAME, "<module>()", id="module-level"),
        pytest.param(_coroutine, "_coroutine()", id="coroutine"),
    ],
)
async def test_get_function_name_names_its_caller(caller: Callable[[], Any], expected: str) -> None:
    name = caller()
    assert (await name if inspect.isawaitable(name) else name) == expected


def test_get_function_name_does_not_call_inspect_stack(monkeypatch: pytest.MonkeyPatch) -> None:
    def _boom(*_args: Any, **_kwargs: Any) -> None:
        raise AssertionError("inspect.stack must not be called")

    monkeypatch.setattr(inspect, "stack", _boom)
    assert _plain_function() == "_plain_function()"


# ── func_debug_logger: lazy formatting ──────────────────────────────────


class _ExplodingRepr:
    """An object whose ``repr`` and ``str`` raise, to prove formatting is skipped."""

    def __repr__(self) -> str:
        raise AssertionError("repr() must not run when DEBUG logging is disabled")

    __str__ = __repr__


def test_func_debug_logger_skips_formatting_when_debug_disabled(caplog: pytest.LogCaptureFixture) -> None:
    @func_debug_logger
    def echo(value: object, **kwargs: object) -> object:
        return _ExplodingRepr()

    with caplog.at_level(logging.INFO, logger=DECORATORS_LOGGER):
        result = echo(_ExplodingRepr(), keyword=_ExplodingRepr())

    assert isinstance(result, _ExplodingRepr)
    assert caplog.text == ""


def test_func_timer_never_formats_the_result(caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch) -> None:
    """Unlike func_debug_logger it logs the duration only, so the result is untouched even with DEBUG on."""
    monkeypatch.setattr(_decorators.time, "perf_counter", lambda: 10.0)

    @func_timer
    def echo() -> object:
        return _ExplodingRepr()

    with caplog.at_level(logging.DEBUG, logger=DECORATORS_LOGGER):
        assert isinstance(echo(), _ExplodingRepr)
    assert caplog.messages == ["echo executed in 0.0000s"]


def test_func_timer_logs_nothing_when_debug_disabled(caplog: pytest.LogCaptureFixture) -> None:
    @func_timer
    def echo() -> int:
        return 1

    with caplog.at_level(logging.INFO, logger=DECORATORS_LOGGER):
        assert echo() == 1
    assert caplog.text == ""


def test_func_debug_logger_wording_unchanged_for_short_values(caplog: pytest.LogCaptureFixture) -> None:
    @func_debug_logger
    def add(a: int, b: int, secret_key: str = "") -> int:
        return a + b

    with caplog.at_level(logging.DEBUG, logger=DECORATORS_LOGGER):
        assert add(1, 2, secret_key="hidden") == 3

    assert "add called with args: (1, 2) and kwargs: {'secret_key': '***'}" in caplog.messages
    assert "add Result: 3" in caplog.messages


def test_func_debug_logger_truncates_large_result(caplog: pytest.LogCaptureFixture) -> None:
    limit = _decorators._MAX_LOGGED_RESULT_CHARS
    payload = "x" * (limit * 4)

    @func_debug_logger
    def big() -> str:
        return payload

    with caplog.at_level(logging.DEBUG, logger=DECORATORS_LOGGER):
        assert big() == payload

    message = next(m for m in caplog.messages if m.startswith("big Result: "))
    assert len(message) < limit + 200
    assert str(len(payload)) in message
    assert payload not in message


# ── typing / coroutine handling ─────────────────────────────────────────


def test_decorators_preserve_metadata_on_sync_functions() -> None:
    def documented(a: int) -> int:
        """Docstring."""
        return a

    for decorator in (func_timer, func_debug_logger):
        wrapped = decorator(documented)
        assert getattr(wrapped, "__name__", None) == "documented"
        assert wrapped.__doc__ == "Docstring."
        assert not inspect.iscoroutinefunction(wrapped)
        assert wrapped(4) == 4


@pytest.mark.parametrize("decorator", [func_timer, func_debug_logger])
async def test_decorators_keep_coroutine_functions_as_coroutine_functions(decorator: Any) -> None:
    async def fetch(a: int) -> int:
        return a * 2

    wrapped = decorator(fetch)
    assert inspect.iscoroutinefunction(wrapped)
    assert wrapped.__name__ == "fetch"
    assert await wrapped(4) == 8


async def test_func_timer_times_the_awaited_work(
    caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch
) -> None:
    clock = {"now": 10.0}
    monkeypatch.setattr(_decorators.time, "perf_counter", lambda: clock["now"])

    @func_timer
    async def work() -> str:
        await asyncio.sleep(0)
        clock["now"] += 2.5  # time passes only while the coroutine is awaited
        return "done"

    with caplog.at_level(logging.DEBUG, logger=DECORATORS_LOGGER):
        assert await work() == "done"

    assert "work executed in 2.5000s" in caplog.messages


async def test_func_debug_logger_logs_awaited_result_not_coroutine(caplog: pytest.LogCaptureFixture) -> None:
    @func_debug_logger
    async def work(secret_key: str = "") -> dict[str, int]:
        return {"answer": 42}

    with caplog.at_level(logging.DEBUG, logger=DECORATORS_LOGGER):
        assert await work(secret_key="hidden") == {"answer": 42}

    assert "work Result: {'answer': 42}" in caplog.messages
    assert "coroutine" not in caplog.text
    assert "hidden" not in caplog.text


async def test_func_debug_logger_async_skips_formatting_when_debug_disabled(caplog: pytest.LogCaptureFixture) -> None:
    @func_debug_logger
    async def work(value: object) -> object:
        return _ExplodingRepr()

    with caplog.at_level(logging.INFO, logger=DECORATORS_LOGGER):
        assert isinstance(await work(_ExplodingRepr()), _ExplodingRepr)
    assert caplog.text == ""


async def test_async_decorators_propagate_exceptions() -> None:
    @func_timer
    @func_debug_logger
    async def fail() -> None:
        raise ValueError("boom")

    with pytest.raises(ValueError, match="boom"):
        await fail()
