"""Overcharge and Era unit behaviour, driven through ``calc_char_stats`` and ``calc_era_stats``.

The expected values are in-game readings of a loaned Cassian Andor at Era level 48 with
Offense, Critical Damage and Health Overcharge at level 4 each: the unit's stats sheet
shows each stat with what Overcharge adds beside it. The stat groups below are the game's
own values for that Era.
"""

from __future__ import annotations

import copy
import logging
from typing import Any

import pytest

from swgoh_comlink import StatCalc
from swgoh_comlink.exceptions import SwgohComlinkValueError
from swgoh_comlink.StatCalc.calculator_async import StatCalcAsync

_ERA = "ERA_TEST"
_UNIT = "CASSIANANDOR"
_TIER_LEVELS = [4, 8, 12]


def _group(*tiers: dict[str, int]) -> dict[str, Any]:
    return {"tierLevels": _TIER_LEVELS, "tiers": list(tiers)}


# Per level of each tier: a percent stat (1e8 = 100%) and Speed (1e8 = 1).
_OVERCHARGE_DATA: dict[str, Any] = {
    "health": _group(
        {"55": 12000000, "5": 500000000}, {"55": 8000000, "5": 400000000}, {"55": 8000000, "5": 200000000}
    ),
    "offense": _group(
        {"48": 12000000, "5": 400000000}, {"48": 9000000, "5": 300000000}, {"48": 9000000, "5": 100000000}
    ),
    "crit_damage": _group({"16": 10000000, "5": 400000000}, {"16": 10000000, "5": 200000000}, {"16": 10000000}),
}

_ERA_DATA: dict[str, Any] = {
    _ERA: {
        "units": [_UNIT],
        "loanedUnits": [_UNIT],
        "levels": {"48": {"unitLevel": 41, "gear": 6, "gearPieces": 4, "relic": 1, "abilityLevel": 45, "rarity": 3}},
    }
}

_STATUS: dict[str, Any] = {
    "unitBaseId": _UNIT,
    "statGroupStatus": [{"id": "offense", "level": 4}, {"id": "crit_damage", "level": 4}, {"id": "health", "level": 4}],
}

# Read in game.
_FINAL = {
    "Strength": 302,
    "Agility": 349,
    "Tactics": 403,
    "Health": 6024,
    "Speed": 120,
    "Physical Damage": 847,
    "Special Damage": 1118,
    "Critical Damage": 1.5,
}
_OVERCHARGE = {"Speed": 52, "Critical Damage": 0.4, "Health": 2891, "Physical Damage": 347, "Special Damage": 536}

# Cassian's gear tier 6 set; an Era level of 4 pieces fills its first four slots.
_GEAR_6 = ["092", "089", "079", "081", "078", "055"]
_SPEED_MOD = {
    "definitionId": "461",
    "level": 15,
    "tier": 5,
    "primaryStat": {"stat": {"unitStatId": 5, "unscaledDecimalValue": "3000000000"}},
    "secondaryStat": [],
}


@pytest.fixture(scope="module")
def era_game_data(game_data: dict[str, Any]) -> dict[str, Any]:
    return {**game_data, "overchargeData": _OVERCHARGE_DATA, "eraData": _ERA_DATA}


@pytest.fixture(scope="module")
def calc(era_game_data: dict[str, Any]) -> StatCalc:
    return StatCalc(game_data=era_game_data)


def _player(*, own: bool = False, loaned_level: int = 48) -> dict[str, Any]:
    roster = []
    if own:
        roster.append(
            {
                "definitionId": f"{_UNIT}:SEVEN_STAR",
                "currentRarity": 7,
                "currentLevel": 41,
                "currentTier": 6,
                "equipment": [{"equipmentId": g, "slot": i} for i, g in enumerate(_GEAR_6[:4])],
                "skill": [],
                "relic": {"currentTier": 1},
                "equippedStatMod": [copy.deepcopy(_SPEED_MOD)],
            }
        )
    return {
        "eraStatusId": _ERA,
        "loanedUnitEraLevel": loaned_level,
        "rosterUnit": roster,
        "eraUnitStatus": [{**_STATUS, "eraLevel": 48}] if own else [],
        "loanedEraUnitStatus": [] if own else [_STATUS],
    }


def _assert_stats(stats: dict[str, Any]) -> None:
    assert {name: stats["final"][name] for name in _FINAL} == pytest.approx(_FINAL)
    assert stats["overcharge"] == pytest.approx(_OVERCHARGE)


def _health_speed(calc: StatCalc, level: int) -> float:
    status = {"statGroupStatus": [{"id": "health", "level": level}]}
    unit = {"defId": _UNIT, "rarity": 7, "level": 41, "gear": 6}
    return calc.calc_char_stats(unit, overcharge=status)["stats"]["overcharge"]["Speed"]


# ── Loaned and own Era units ─────────────────────────────────────────────


def test_loaned_unit_matches_in_game_readings(calc: StatCalc) -> None:
    player = _player()
    snapshot = copy.deepcopy(player)

    (unit,) = [u for u in calc.calc_era_stats(player) if u["loaned"]]

    assert (unit["defId"], unit["rarity"], unit["level"], unit["gear"], unit["eraLevel"]) == (_UNIT, 7, 41, 6, 48)
    assert [g["equipmentId"] for g in unit["equipped"]] == _GEAR_6[:4]
    _assert_stats(unit["stats"])
    # A loaned unit adds nothing to the player's Galactic Power.
    assert "gp" not in unit
    assert "gp" not in unit["stats"]
    assert player == snapshot


def test_own_era_unit_leaves_its_mods_out(calc: StatCalc) -> None:
    player = _player(own=True)
    snapshot = copy.deepcopy(player)

    own = [u for u in calc.calc_era_stats(player) if not u["loaned"]]

    assert len(own) == 1
    assert own[0]["eraLevel"] == 48
    # The +30 Speed mod is not applied: Era modes apply no mods.
    _assert_stats(own[0]["stats"])
    assert isinstance(own[0]["gp"], int)
    assert player == snapshot


def test_era_units_come_in_era_order_own_first(calc: StatCalc) -> None:
    assert [u["loaned"] for u in calc.calc_era_stats(_player(own=True))] == [False, True]


def test_a_unit_without_overcharge_gets_an_empty_bucket(calc: StatCalc) -> None:
    player = _player()
    player["loanedEraUnitStatus"] = []

    (unit,) = calc.calc_era_stats(player)

    assert unit["stats"]["overcharge"] == {}
    assert unit["stats"]["final"]["Speed"] == _FINAL["Speed"]


def test_loaned_units_are_skipped_without_their_era_level(calc: StatCalc, caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.WARNING):
        assert calc.calc_era_stats(_player(loaned_level=0)) == []

    assert "loaned units skipped" in caplog.text


# ── Overcharge levels ────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("level", "speed"),
    [
        pytest.param(4, 20, id="first tier full"),
        pytest.param(5, 24, id="one level into the second tier"),
        pytest.param(24, 76, id="every tier full"),
        pytest.param(30, 76, id="levels past the last tier add nothing"),
    ],
)
def test_levels_fill_tiers_in_order(calc: StatCalc, level: int, speed: int) -> None:
    assert _health_speed(calc, level) == speed


def test_percentages_are_floored_to_whole_units(calc: StatCalc) -> None:
    # What the percentages apply to is pinned by the in-game readings above: the gear's other stats
    # are left out, so Physical Damage gains 347 and not 406 (48% of base plus gear).
    unit = {"defId": _UNIT, "rarity": 7, "level": 41, "gear": 6}

    added = calc.calc_char_stats(unit, overcharge=_STATUS)["stats"]["overcharge"]

    assert all(float(added[name]).is_integer() for name in ("Health", "Physical Damage", "Special Damage"))


def test_an_unknown_stat_group_is_skipped(calc: StatCalc, caplog: pytest.LogCaptureFixture) -> None:
    status = {"statGroupStatus": [{"id": "not_a_group", "level": 3}]}

    with caplog.at_level(logging.WARNING):
        result = calc.calc_char_stats({"defId": _UNIT, "rarity": 7, "level": 41, "gear": 6}, overcharge=status)

    assert result["stats"]["overcharge"] == {}
    assert "not_a_group" in caplog.text


def test_without_the_argument_there_is_no_bucket(calc: StatCalc) -> None:
    unit = {"defId": _UNIT, "rarity": 7, "level": 41, "gear": 6}

    plain = calc.calc_char_stats(dict(unit))
    charged = calc.calc_char_stats(dict(unit), overcharge=_STATUS)

    assert "overcharge" not in plain["stats"]
    assert charged["stats"]["final"] == plain["stats"]["final"]


# ── Errors ───────────────────────────────────────────────────────────────


def test_datacron_and_overcharge_cannot_be_combined(calc: StatCalc) -> None:
    with pytest.raises(SwgohComlinkValueError, match="cannot be combined"):
        calc.calc_char_stats({"defId": _UNIT, "rarity": 7, "level": 41, "gear": 6}, {"affix": []}, overcharge=_STATUS)


def test_game_data_without_overcharge_tables_is_refused(game_data: dict[str, Any]) -> None:
    calc = StatCalc(game_data=game_data)

    with pytest.raises(SwgohComlinkValueError, match="no Overcharge tables"):
        calc.calc_char_stats({"defId": _UNIT, "rarity": 7, "level": 41, "gear": 6}, overcharge=_STATUS)
    with pytest.raises(SwgohComlinkValueError, match="no Era or Overcharge tables"):
        calc.calc_era_stats(_player())


@pytest.mark.parametrize(
    ("player_era", "era_id", "message"),
    [
        pytest.param(None, None, "no current Era", id="no era"),
        pytest.param("ERA_UNKNOWN", None, "not in the game data", id="unknown era"),
    ],
)
def test_the_era_must_be_known(calc: StatCalc, player_era: str | None, era_id: str | None, message: str) -> None:
    player = {**_player(), "eraStatusId": player_era}

    with pytest.raises(SwgohComlinkValueError, match=message):
        calc.calc_era_stats(player, era_id)


def test_era_id_overrides_the_players_era(calc: StatCalc) -> None:
    player = {**_player(), "eraStatusId": None}

    (unit,) = calc.calc_era_stats(player, _ERA)

    _assert_stats(unit["stats"])


# ── Async ────────────────────────────────────────────────────────────────


async def test_async_calculations_match_sync(era_game_data: dict[str, Any], calc: StatCalc) -> None:
    unit = {"defId": _UNIT, "rarity": 7, "level": 41, "gear": 6}
    async with StatCalcAsync(game_data=era_game_data) as acalc:
        assert await acalc.acalc_era_stats(_player(own=True)) == calc.calc_era_stats(_player(own=True))
        assert await acalc.acalc_char_stats(dict(unit), overcharge=_STATUS) == calc.calc_char_stats(
            dict(unit), overcharge=_STATUS
        )
