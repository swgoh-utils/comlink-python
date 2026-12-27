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
    assert player == snapshot


def test_era_units_carry_no_gp(calc: StatCalc) -> None:
    # Neither the player's own Era units nor loaned units add to the player's Galactic Power.
    units = calc.calc_era_stats(_player(own=True))

    assert [u["loaned"] for u in units] == [False, True]
    assert all("gp" not in u and "gp" not in u["stats"] for u in units)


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


# ── Player and roster calculations ───────────────────────────────────────


def _raw_unit(base_id: str = _UNIT, *, gear: int = 6, pieces: int = 4) -> dict[str, Any]:
    return {
        "definitionId": f"{base_id}:SEVEN_STAR",
        "currentRarity": 7,
        "currentLevel": 41,
        "currentTier": gear,
        "equipment": [{"equipmentId": g, "slot": i} for i, g in enumerate(_GEAR_6[:pieces])],
        "skill": [],
        "relic": {"currentTier": 1},
        "equippedStatMod": [],
    }


def _own_player() -> dict[str, Any]:
    """A player who owns the Era unit, without mods as the game keeps it, and one other character."""
    return {**_player(own=True), "rosterUnit": [_raw_unit(), _raw_unit("BOSSK", pieces=0)]}


def _buckets(units: list[dict[str, Any]]) -> dict[str, Any]:
    return {u["definitionId"].split(":")[0]: u["stats"].get("overcharge") for u in units}


def test_calc_player_stats_includes_own_overcharge(calc: StatCalc) -> None:
    unit, other = calc.calc_player_stats(_own_player())["rosterUnit"]

    _assert_stats(unit["stats"])
    assert "overcharge" not in other["stats"]
    # An Era unit adds nothing to the player's Galactic Power until its Era ends.
    assert "gp" not in unit
    assert "gp" not in unit["stats"]
    assert other["gp"] > 0


def test_overcharge_does_not_change_a_units_gp(calc: StatCalc) -> None:
    assert calc.calc_char_stats(_raw_unit(), overcharge=_STATUS)["gp"] == calc.calc_char_stats(_raw_unit())["gp"]


def test_owned_unit_matches_in_game_readings(era_game_data: dict[str, Any]) -> None:
    """A player's own Moroff at Era level 35, read from its stats sheet: each stat, and what Overcharge adds."""
    moroff = {
        "combatType": 1,
        "primaryStat": 2,
        "masteryModifierID": "strength_role_attacker_mastery",
        "skills": [],
        # The game's own values for gear tier 5 and 3 stars.
        "gearLvl": {
            "5": {
                "gear": ["083", "043", "086", "057", "084", "079"],
                "stats": {"1": 885e8, "2": 85e8, "3": 53e8, "4": 66e8, "5": 122e8, "6": 137e8},
            }
        },
        "growthModifiers": {"3": {"2": 3.6e8, "3": 2.7e8, "4": 2.7e8}},
    }
    calc = StatCalc(game_data={**era_game_data, "unitData": {**era_game_data["unitData"], "MOROFF": moroff}})
    unit = {
        **_raw_unit("MOROFF"),
        "definitionId": "MOROFF:THREE_STAR",
        "currentRarity": 3,
        "currentLevel": 25,
        "currentTier": 5,
        "equipment": [{"equipmentId": "083", "slot": 0}, {"equipmentId": "043", "slot": 1}],
    }
    levels = {"crit_damage": 4, "offense": 4, "health": 5}
    status = {"unitBaseId": "MOROFF", "statGroupStatus": [{"id": g, "level": n} for g, n in levels.items()]}

    stats = calc.calc_player_stats({"rosterUnit": [unit], "eraUnitStatus": [status]})["rosterUnit"][0]["stats"]

    final = {"Speed": 122, "Health": 4360, "Physical Damage": 402, "Special Damage": 379, "Critical Damage": 1.5}
    added = {"Speed": 56, "Health": 2259, "Physical Damage": 183, "Special Damage": 181, "Critical Damage": 0.4}
    assert {name: stats["final"][name] for name in final} == pytest.approx(final)
    assert stats["overcharge"] == pytest.approx(added)


def test_calc_player_stats_includes_it_for_every_player_of_a_list(calc: StatCalc) -> None:
    first, second = calc.calc_player_stats([_own_player(), {"rosterUnit": [_raw_unit()]}])

    assert _buckets(first["rosterUnit"])[_UNIT] == pytest.approx(_OVERCHARGE)
    assert _buckets(second["rosterUnit"]) == {_UNIT: None}


def test_loaned_overcharge_is_not_given_to_the_players_own_copy(calc: StatCalc) -> None:
    player = {**_player(), "rosterUnit": [_raw_unit()]}
    assert player["loanedEraUnitStatus"]

    assert _buckets(calc.calc_player_stats(player)["rosterUnit"]) == {_UNIT: None}


def test_calc_roster_stats_takes_the_statuses(calc: StatCalc) -> None:
    player = _own_player()

    units = calc.calc_roster_stats(player["rosterUnit"], overcharge=player["eraUnitStatus"])

    assert _buckets(units) == {_UNIT: pytest.approx(_OVERCHARGE), "BOSSK": None}


def test_calc_roster_stats_takes_the_statuses_for_a_legacy_dict(calc: StatCalc) -> None:
    unit = {"currentRarity": 7, "currentLevel": 41, "currentTier": 6, "gear": _GEAR_6[:4]}

    result = calc.calc_roster_stats({_UNIT: [unit]}, overcharge=[_STATUS])

    _assert_stats(result[_UNIT][0]["stats"])


def test_a_datacron_and_overcharge_each_add_to_final_on_their_own(era_game_data: dict[str, Any]) -> None:
    # Armor is converted to a percentage non-linearly, so a bucket converted on top of the other would differ.
    calc = StatCalc(game_data={**era_game_data, "overchargeData": {"defense": _group({"49": 20000000})}})
    status = {"unitBaseId": _UNIT, "statGroupStatus": [{"id": "defense", "level": 4}]}
    datacron = {
        "id": "dc",
        "affix": [{"abilityId": "", "statType": 49, "statValue": "50000000", "requiredRelicTier": 1}],
    }
    player = {**_own_player(), "eraUnitStatus": [status], "datacron": [datacron]}

    both = calc.calc_player_stats(player, datacron_id="dc")["rosterUnit"][0]["stats"]

    assert both["overcharge"]["Armor"] > 0
    assert both["overcharge"] == calc.calc_char_stats(_raw_unit(), overcharge=status)["stats"]["overcharge"]
    assert both["datacron"] == calc.calc_char_stats(_raw_unit(), datacron)["stats"]["datacron"]


def test_defense_penetration_raises_both_penetration_stats(era_game_data: dict[str, Any]) -> None:
    calc = StatCalc(game_data={**era_game_data, "overchargeData": {"pen": _group({"50": 20000000, "5": 600000000})}})
    unit = {"defId": "KUIIL", "rarity": 7, "level": 85, "gear": 12}
    status = {"statGroupStatus": [{"id": "pen", "level": 4}]}

    stats = calc.calc_char_stats(unit, overcharge=status)["stats"]

    # No gear is equipped, so final is the base the 80% applies to.
    expected = {name: stats["final"][name] * 8 // 10 for name in ("Armor Penetration", "Resistance Penetration")}
    assert all(expected.values())
    assert stats["overcharge"] == pytest.approx({**expected, "Speed": 24})


def test_players_are_calculated_without_the_overcharge_tables(
    game_data: dict[str, Any], caplog: pytest.LogCaptureFixture
) -> None:
    calc = StatCalc(game_data=game_data)

    with caplog.at_level(logging.WARNING):
        players = calc.calc_player_stats([_own_player(), _own_player()])

    assert _buckets(players[0]["rosterUnit"]) == {_UNIT: None, "BOSSK": None}
    assert players[0]["rosterUnit"][0]["stats"]["final"]["Speed"] == _FINAL["Speed"]
    assert caplog.text.count("no Overcharge tables") == 1


def test_a_player_without_overcharge_levels_logs_nothing(
    game_data: dict[str, Any], caplog: pytest.LogCaptureFixture
) -> None:
    status = {"unitBaseId": _UNIT, "statGroupStatus": [{"id": "health", "level": 0}]}

    with caplog.at_level(logging.WARNING):
        StatCalc(game_data=game_data).calc_player_stats({**_own_player(), "eraUnitStatus": [status]})

    assert "Overcharge" not in caplog.text


class _OldRosterSignature(StatCalc):
    def calc_roster_stats(self, units: Any, datacron: dict[str, Any] | None = None) -> Any:  # ty: ignore[incompatible-method-override]
        return super().calc_roster_stats(units, datacron)


class _OldCharSignature(StatCalc):
    def calc_char_stats(self, unit: Any, datacron: dict[str, Any] | None = None) -> dict[str, Any]:  # ty: ignore[incompatible-method-override]
        return super().calc_char_stats(unit, datacron)


class _ForwardingOverride(StatCalc):
    def calc_char_stats(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
        return super().calc_char_stats(*args, **kwargs)


@pytest.mark.parametrize("subclass", [_OldRosterSignature, _OldCharSignature])
def test_an_override_without_overcharge_still_calculates_players(
    era_game_data: dict[str, Any], caplog: pytest.LogCaptureFixture, subclass: type[StatCalc]
) -> None:
    with caplog.at_level(logging.WARNING):
        players = subclass(game_data=era_game_data).calc_player_stats([_own_player(), _own_player()])

    assert _buckets(players[0]["rosterUnit"]) == {_UNIT: None, "BOSSK": None}
    assert players[0]["rosterUnit"][0]["stats"]["final"]["Speed"] == _FINAL["Speed"]
    assert caplog.text.count("does not accept 'overcharge'") == 1


def test_an_override_that_forwards_keywords_gets_overcharge(era_game_data: dict[str, Any]) -> None:
    unit, _ = _ForwardingOverride(game_data=era_game_data).calc_player_stats(_own_player())["rosterUnit"]

    _assert_stats(unit["stats"])


def test_era_units_are_calculated_with_gp_turned_off(era_game_data: dict[str, Any]) -> None:
    class NoGp(StatCalc):
        _FIXED_CALC_GP = False

    own, loaned = NoGp(game_data=era_game_data).calc_era_stats(_player(own=True))

    assert "gp" not in own
    assert "gp" not in loaned


# ── Errors ───────────────────────────────────────────────────────────────


def test_game_data_without_overcharge_tables_is_refused(game_data: dict[str, Any]) -> None:
    calc = StatCalc(game_data=game_data)

    with pytest.raises(SwgohComlinkValueError, match="no Overcharge tables"):
        calc.calc_char_stats({"defId": _UNIT, "rarity": 7, "level": 41, "gear": 6}, overcharge=_STATUS)
    with pytest.raises(SwgohComlinkValueError, match="no Overcharge tables"):
        calc.calc_roster_stats(_player(own=True)["rosterUnit"], overcharge=[_STATUS])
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


def test_an_era_other_than_the_players_is_refused(era_game_data: dict[str, Any]) -> None:
    # The player's Era level and Overcharge belong to the current Era, so another one cannot be built from them.
    calc = StatCalc(game_data={**era_game_data, "eraData": {**_ERA_DATA, "ERA_OTHER": _ERA_DATA[_ERA]}})

    with pytest.raises(SwgohComlinkValueError, match="'ERA_OTHER' is not the player's current Era"):
        calc.calc_era_stats(_player(), "ERA_OTHER")
    assert calc.calc_era_stats(_player(), _ERA) == calc.calc_era_stats(_player())


def test_era_id_is_used_when_the_player_names_no_era(calc: StatCalc) -> None:
    player = {**_player(), "eraStatusId": None}

    (unit,) = calc.calc_era_stats(player, _ERA)

    _assert_stats(unit["stats"])


# ── Async ────────────────────────────────────────────────────────────────


async def test_async_calculations_match_sync(era_game_data: dict[str, Any], calc: StatCalc) -> None:
    unit = {"defId": _UNIT, "rarity": 7, "level": 41, "gear": 6}
    async with StatCalcAsync(game_data=era_game_data) as acalc:
        era_units = await acalc.acalc_era_stats(_player(own=True))
        assert era_units == calc.calc_era_stats(_player(own=True))
        assert all("gp" not in u and "gp" not in u["stats"] for u in era_units)
        assert await acalc.acalc_char_stats(dict(unit), overcharge=_STATUS) == calc.calc_char_stats(
            dict(unit), overcharge=_STATUS
        )
        for players in (_own_player, lambda: [_own_player(), _own_player()]):
            assert await acalc.acalc_player_stats(players()) == calc.calc_player_stats(players())
        roster = _own_player()["rosterUnit"]
        assert await acalc.acalc_roster_stats(copy.deepcopy(roster), overcharge=[_STATUS]) == calc.calc_roster_stats(
            copy.deepcopy(roster), overcharge=[_STATUS]
        )
