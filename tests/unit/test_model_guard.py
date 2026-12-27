"""A ``decode_as`` model passed to StatCalc or a helper is refused with a message that says what to do."""

from __future__ import annotations

import inspect
import re
import subprocess
import sys
import typing
from collections.abc import Callable
from typing import Any

import pytest

from swgoh_comlink import StatCalc, StatCalcAsync, helpers, models
from swgoh_comlink._modelguard import rejects_models
from swgoh_comlink.exceptions import SwgohComlinkTypeError, SwgohComlinkValueError

# A parameter that takes a response, or part of one, is annotated with one of these.
RESPONSE = re.compile(r"Mapping\[str, Any\]|Wire|_Record")
MANY = re.compile(r"^(Sequence|list)\[")

Function = Callable[..., Any]


def response_params(function: Function) -> list[tuple[str, bool]]:
    """The parameters of *function* that take a response, each with whether it takes a list of records."""
    return [
        (name, bool(MANY.match(str(param.annotation))))
        for name, param in inspect.signature(function).parameters.items()
        if RESPONSE.search(str(param.annotation))
    ]


HELPERS: dict[str, Function] = {
    name: function
    for name in sorted(helpers.__all__)
    if inspect.isfunction(function := getattr(helpers, name)) and response_params(function)
}
CALCULATOR: dict[str, Function] = {
    "calc_player_stats": StatCalc.calc_player_stats,
    "calc_char_stats": StatCalc.calc_char_stats,
    "calc_ship_stats": StatCalc.calc_ship_stats,
    "calc_char_gp": StatCalc.calc_char_gp,
    "calc_ship_gp": StatCalc.calc_ship_gp,
}
CALCULATOR_ASYNC: dict[str, Function] = {
    "acalc_player_stats": StatCalcAsync.acalc_player_stats,
    "acalc_char_stats": StatCalcAsync.acalc_char_stats,
    "acalc_ship_stats": StatCalcAsync.acalc_ship_stats,
}
FUNCTIONS = {**HELPERS, **CALCULATOR, **CALCULATOR_ASYNC}
# One row per function, on its first response parameter: a row fails when its function loses the guard. The guard
# is one shared decorator that checks every argument alike, so the other parameters of a function would walk the
# same path. Rows for a single record and for a list of them are both here; a model in a later position, in a
# tuple, and in an async function of its own are the tests further down.
FIRST_PARAM = {function_name: response_params(function)[0] for function_name, function in FUNCTIONS.items()}
CASES = [
    pytest.param(function_name, name, many, id=f"{function_name}-{name}")
    for function_name, (name, many) in FIRST_PARAM.items()
]


def test_every_function_that_takes_a_response_is_covered() -> None:
    """A helper added later is picked up by its annotations; this pins how many there are today."""
    assert len(HELPERS) == 33
    assert all(response_params(function) for function in (*CALCULATOR.values(), *CALCULATOR_ASYNC.values()))
    assert len(FUNCTIONS) == len(HELPERS) + 8
    assert len(CASES) == len(FUNCTIONS)
    # Both kinds of row are in the table: a single record, and a list of records.
    assert {many for _, many in FIRST_PARAM.values()} == {True, False}


@pytest.mark.parametrize(("function_name", "name", "many"), CASES)
async def test_a_model_is_refused_with_a_message_that_says_what_to_do(
    function_name: str, name: str, many: bool, game_data: dict[str, Any]
) -> None:
    """The check runs before the function body, so no other argument is needed to reach it."""
    model = models.Unit(definition_id="BOSSK:SEVEN_STAR")
    function = FUNCTIONS[function_name]
    owner: list[Any] = []
    if function_name in CALCULATOR:
        owner = [StatCalc(game_data=game_data)]
    elif function_name in CALCULATOR_ASYNC:
        owner = [StatCalcAsync(game_data=game_data)]

    with pytest.raises(SwgohComlinkTypeError) as caught:
        result = function(*owner, **{name: [model] if many else model})
        if inspect.isawaitable(result):
            await result

    message = str(caught.value)
    kind = "a list of msgspec models (Unit)" if many else "a msgspec model (Unit)"
    assert message.startswith(f"{function_name}(): '{name}' is {kind}, and this function reads dictionaries.")
    assert "without decode_as" in message
    assert "msgspec.to_builtins()" in message


async def test_the_roster_methods_refuse_models_too(game_data: dict[str, Any]) -> None:
    """Their `units` parameter is annotated `Any`, so the table above does not find them."""
    units = [models.Unit(definition_id="BOSSK:SEVEN_STAR")]
    expected = r"calc_roster_stats\(\): 'units' is a list of msgspec models \(Unit\)"
    with pytest.raises(SwgohComlinkTypeError, match=expected):
        StatCalc(game_data=game_data).calc_roster_stats(units)
    with pytest.raises(SwgohComlinkTypeError, match="a" + expected):
        await StatCalcAsync(game_data=game_data).acalc_roster_stats(units)


def test_a_model_given_by_position_is_named(game_data: dict[str, Any]) -> None:
    player = models.PlayerProfile(name="p")
    with pytest.raises(
        SwgohComlinkTypeError, match=r"calc_player_stats\(\): 'players' is a msgspec model \(PlayerProfile\)"
    ):
        StatCalc(game_data=game_data).calc_player_stats(player)  # ty: ignore[no-matching-overload]
    with pytest.raises(SwgohComlinkTypeError, match=r"'unit_list' is a list of msgspec models \(UnitDef\)"):
        helpers.get_omicron_breakdown([], [], [models.UnitDef()])  # ty: ignore[invalid-argument-type]
    with pytest.raises(SwgohComlinkTypeError, match=r"'units_collection' is a list of msgspec models \(UnitDef\)"):
        helpers.get_playable_units((models.UnitDef(),))  # ty: ignore[invalid-argument-type]


def test_the_error_is_a_type_error_and_a_library_error() -> None:
    with pytest.raises(TypeError):
        helpers.get_playable_units([models.UnitDef()])  # ty: ignore[invalid-argument-type]


def test_dictionaries_are_passed_through() -> None:
    unit = {"baseId": "BOSSK", "rarity": 7, "obtainable": True, "obtainableTime": "0"}
    assert helpers.get_playable_units([unit]) == [unit]
    assert helpers.get_playable_units([]) == []


def test_other_wrong_arguments_still_reach_the_functions_own_check() -> None:
    with pytest.raises(SwgohComlinkValueError, match="'units_collection' must be a list"):
        helpers.get_playable_units("units")  # ty: ignore[invalid-argument-type]


def test_a_guarded_function_keeps_its_signature_and_kind() -> None:
    assert list(inspect.signature(helpers.get_playable_units).parameters) == ["units_collection"]
    assert "return" in typing.get_type_hints(helpers.get_unit_abilities)
    assert inspect.iscoroutinefunction(StatCalcAsync.acalc_player_stats)
    assert not inspect.iscoroutinefunction(StatCalc.calc_player_stats)
    assert helpers.get_playable_units.__doc__


async def test_an_async_function_is_refused_when_awaited_and_runs_otherwise() -> None:
    @rejects_models
    async def read(record: Any) -> Any:
        return record

    assert await read({"a": 1}) == {"a": 1}
    with pytest.raises(SwgohComlinkTypeError, match=r"read\(\): 'record' is a msgspec model \(Unit\)"):
        await read(models.Unit())


def test_the_check_does_not_import_msgspec() -> None:
    script = (
        "import sys\n"
        "from swgoh_comlink import helpers\n"
        "assert helpers.get_playable_units([]) == []\n"
        "assert 'msgspec' not in sys.modules, 'msgspec was imported'\n"
    )
    subprocess.run([sys.executable, "-c", script], check=True)
