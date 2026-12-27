"""The ``timeout`` and ``game_data_timeout`` arguments: their defaults, how they reach requests, and what is rejected.

Both arguments go through one check in the shared base class, so the tables of rejected values run on one
argument of one client; ``test_each_timeout_argument_is_checked_on_each_client`` shows that each argument of
each client reaches that check.
"""

from __future__ import annotations

import inspect
import sys
from typing import Any

import httpx as legacy_httpx
import httpx2
import pytest

from swgoh_comlink import SwgohComlink, SwgohComlinkAsync, _http
from swgoh_comlink._base import DEFAULT_TIMEOUT, GAME_DATA_TIMEOUT
from swgoh_comlink._http import httpx
from swgoh_comlink.exceptions import SwgohComlinkException, SwgohComlinkTypeError, SwgohComlinkValueError
from tests.http_mock import HTTPMock
from tests.unit.support import PLAYER_URL, STATS_URL, URL, Call, Client, MakeComlink


def _request_timeout(http_mock: HTTPMock, url: str) -> dict[str, float | None]:
    request = http_mock.get_request(url=url)
    assert request is not None
    return request.extensions["timeout"]


# ── What a request is sent with ─────────────────────────────────────────


async def test_timeouts_default_to_todays_values(make_comlink: MakeComlink, call: Call, http_mock: HTTPMock) -> None:
    http_mock.add_response(url=PLAYER_URL, json={})
    http_mock.add_response(url=f"{URL}/data", json={})
    http_mock.add_response(url=f"{STATS_URL}/api", json=[])
    comlink = make_comlink()

    await call(comlink, "get_player", allycode=123456789)
    await call(comlink, "get_game_data", version="v", items=1)
    await call(comlink, "get_unit_stats", request_payload=[{}])

    assert (comlink.timeout, comlink.game_data_timeout) == (None, None)
    assert comlink.client.timeout == comlink.stats_client.timeout == httpx.Timeout(DEFAULT_TIMEOUT)
    assert _request_timeout(http_mock, PLAYER_URL) == httpx.Timeout(120.0).as_dict()
    assert _request_timeout(http_mock, f"{STATS_URL}/api") == httpx.Timeout(120.0).as_dict()
    assert _request_timeout(http_mock, f"{URL}/data") == httpx.Timeout(GAME_DATA_TIMEOUT).as_dict()
    assert GAME_DATA_TIMEOUT == 300.0


async def test_timeouts_are_passed_through(make_comlink: MakeComlink, call: Call, http_mock: HTTPMock) -> None:
    http_mock.add_response(url=PLAYER_URL, json={})
    http_mock.add_response(url=f"{URL}/data", json={})
    http_mock.add_response(url=f"{STATS_URL}/api", json=[])
    data_timeout = httpx.Timeout(600.0, connect=2.0)
    comlink = make_comlink(timeout=7.5, game_data_timeout=data_timeout)

    await call(comlink, "get_player", allycode=123456789)
    await call(comlink, "get_game_data", version="v", items=1)
    await call(comlink, "get_unit_stats", request_payload=[{}])

    assert (comlink.timeout, comlink.game_data_timeout) == (7.5, data_timeout)
    assert _request_timeout(http_mock, PLAYER_URL) == httpx.Timeout(7.5).as_dict()
    assert _request_timeout(http_mock, f"{STATS_URL}/api") == httpx.Timeout(7.5).as_dict()
    assert _request_timeout(http_mock, f"{URL}/data") == data_timeout.as_dict()


async def test_each_timeout_leaves_the_other_alone(make_comlink: MakeComlink, call: Call, http_mock: HTTPMock) -> None:
    http_mock.add_response(url=PLAYER_URL, json={})
    http_mock.add_response(url=f"{URL}/data", json={})
    split = httpx.Timeout(60.0, connect=1.0)
    comlink = make_comlink(timeout=split)

    await call(comlink, "get_player", allycode=123456789)
    await call(comlink, "get_game_data", version="v", items=1)

    assert comlink.client.timeout == comlink.stats_client.timeout == split
    assert _request_timeout(http_mock, PLAYER_URL) == split.as_dict()
    assert _request_timeout(http_mock, f"{URL}/data") == httpx.Timeout(GAME_DATA_TIMEOUT).as_dict()


# ── What is rejected ────────────────────────────────────────────────────


@pytest.mark.parametrize("bad", [True, "5", [5], object()])
def test_timeout_type_is_checked(bad: Any) -> None:
    with pytest.raises(SwgohComlinkTypeError, match="^timeout must be a number"):
        SwgohComlink(timeout=bad)


@pytest.mark.parametrize(
    "bad",
    [0, 0.0, -1, float("nan"), float("inf"), float("-inf"), 10**400, -(10**400), int(sys.float_info.max) + 1],
    ids=["0", "0.0", "-1", "nan", "inf", "-inf", "huge-int", "huge-negative-int", "int-past-float-max"],
)
def test_timeout_value_is_checked(bad: float) -> None:
    with pytest.raises(SwgohComlinkValueError, match="^timeout must be a finite, positive number"):
        SwgohComlink(timeout=bad)


@pytest.mark.parametrize("name", ["timeout", "game_data_timeout"])
@pytest.mark.parametrize(
    ("bad", "error", "message"),
    [
        pytest.param("5", SwgohComlinkTypeError, "must be a number", id="wrong-type"),
        pytest.param(0, SwgohComlinkValueError, "must be a finite, positive number", id="wrong-value"),
    ],
)
def test_each_timeout_argument_is_checked_on_each_client(
    make_comlink: MakeComlink, name: str, bad: object, error: type[SwgohComlinkException], message: str
) -> None:
    with pytest.raises(error, match=f"^{name} {message}"):
        make_comlink(**{name: bad})


# The Timeout class of the HTTP package that is NOT active, so this holds on either backend.
OTHER_TIMEOUT: type[Any] = legacy_httpx.Timeout if _http.BACKEND == "httpx2" else httpx2.Timeout


@pytest.mark.parametrize("name", ["timeout", "game_data_timeout"])
def test_other_packages_timeout_is_rejected_by_name(make_comlink: MakeComlink, name: str) -> None:
    other = OTHER_TIMEOUT(5.0)
    with pytest.raises(SwgohComlinkTypeError) as info:
        make_comlink(**{name: other})
    other_name = f"{type(other).__module__.partition('.')[0]}.Timeout"
    assert str(info.value) == (
        f"{name} must be a number, None or an instance of {httpx.__name__}.Timeout, got {other_name}."
    )
    assert other_name != f"{httpx.__name__}.Timeout"


# ── What is accepted ────────────────────────────────────────────────────


@pytest.mark.parametrize("value", [1, 0.25, 120.0])
def test_positive_numbers_are_accepted(make_comlink: MakeComlink, value: float) -> None:
    comlink = make_comlink(timeout=value, game_data_timeout=value)
    assert comlink.timeout == comlink.game_data_timeout == value
    assert comlink.client.timeout == httpx.Timeout(value)


def test_largest_int_a_float_can_hold_is_accepted(make_comlink: MakeComlink) -> None:
    """An int is accepted while it is no larger than the largest float; past that it is rejected (see above)."""
    largest = int(sys.float_info.max)
    comlink = make_comlink(timeout=largest, game_data_timeout=largest)
    assert comlink.timeout == comlink.game_data_timeout == largest


def test_no_timeout_object_is_passed_through(make_comlink: MakeComlink) -> None:
    unlimited = httpx.Timeout(None)
    comlink = make_comlink(timeout=unlimited, game_data_timeout=unlimited)
    assert comlink.timeout is comlink.game_data_timeout is unlimited
    assert comlink.client.timeout == unlimited


@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
def test_docstring_says_a_timeout_object_is_passed_through(cls: type[Client]) -> None:
    doc = " ".join((inspect.getdoc(cls) or "").split())
    assert "a ``Timeout`` is passed through as given, unchecked" in doc
