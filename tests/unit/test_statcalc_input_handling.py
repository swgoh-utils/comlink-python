"""StatCalc input handling: raw crew, unknown units, and the async constructor.

Uses tests/resources/example-player.json with the shared ``game_data`` fixture, so it runs offline.
"""

from __future__ import annotations

import copy
import json
import logging
from pathlib import Path
from typing import Any

import pytest

from swgoh_comlink import StatCalc, StatCalcAsync
from swgoh_comlink.exceptions import SwgohComlinkValueError

_PLAYER_FILE = Path(__file__).resolve().parent.parent / "resources" / "example-player.json"


@pytest.fixture(scope="module")
def player() -> dict[str, Any]:
    return json.loads(_PLAYER_FILE.read_text())


@pytest.fixture(scope="module")
def calc(game_data: dict[str, Any]) -> StatCalc:
    return StatCalc(game_data=game_data)


def _def_id(unit: dict[str, Any]) -> str:
    return unit["definitionId"].split(":")[0]


def _crewed_ship(
    roster: list[dict[str, Any]], unit_data: dict[str, Any]
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Return a deep-copied ship and its raw crew, straight from the roster."""
    for unit in roster:
        crew_ids = unit_data.get(_def_id(unit), {}).get("crew", [])
        if unit_data.get(_def_id(unit), {}).get("combatType") != 2 or not crew_ids:
            continue
        crew = [copy.deepcopy(c) for c in roster if _def_id(c) in crew_ids]
        if len(crew) == len(crew_ids):
            return copy.deepcopy(unit), crew
    raise ValueError("No crewed ship in the roster")


# ── Finding 1: calc_ship_stats with crew that was never calculated ───────


class TestShipStatsWithRawCrew:
    def test_fresh_raw_crew_matches_precalculated_crew(self, calc, game_data, player):
        ship, crew = _crewed_ship(player["rosterUnit"], game_data["unitData"])
        precalculated = [calc.calc_char_stats(copy.deepcopy(c)) for c in crew]
        expected = calc.calc_ship_stats(copy.deepcopy(ship), precalculated)

        result = calc.calc_ship_stats(copy.deepcopy(ship), crew)

        assert result["stats"] == expected["stats"]
        assert result["gp"] == expected["gp"]

    def test_normalized_crew_without_gp_matches_precalculated_crew(self, calc, game_data, player):
        ship, crew = _crewed_ship(player["rosterUnit"], game_data["unitData"])
        precalculated = [calc.calc_char_stats(copy.deepcopy(c)) for c in crew]
        expected = calc.calc_ship_stats(copy.deepcopy(ship), precalculated)

        normalized = [
            {
                "defId": _def_id(c),
                "rarity": c["currentRarity"],
                "level": c["currentLevel"],
                "gear": c["currentTier"],
                "equipped": c.get("equipment", []),
                "equippedStatMod": c.get("equippedStatMod"),
                "relic": c.get("relic"),
                "skills": [{"id": s["id"], "tier": s["tier"] + 2} for s in c.get("skill", [])],
                "purchasedAbilityId": c.get("purchasedAbilityId", []),
            }
            for c in crew
        ]
        norm_ship = {
            "defId": _def_id(ship),
            "rarity": ship["currentRarity"],
            "level": ship["currentLevel"],
            "skills": [{"id": s["id"], "tier": s["tier"] + 2} for s in ship.get("skill", [])],
        }

        result = calc.calc_ship_stats(norm_ship, normalized)

        assert result["gp"] == expected["gp"]
        assert result["stats"] == expected["stats"]

    def test_crew_already_carrying_gp_keeps_that_gp(self, calc, game_data, player):
        ship, crew = _crewed_ship(player["rosterUnit"], game_data["unitData"])
        calculated = [calc.calc_char_stats(copy.deepcopy(c)) for c in crew]
        baseline = calc.calc_ship_stats(copy.deepcopy(ship), calculated)["gp"]

        inflated = copy.deepcopy(calculated)
        inflated[0]["gp"] += 10_000

        assert calc.calc_ship_stats(copy.deepcopy(ship), inflated)["gp"] > baseline

    def test_callers_crew_dicts_are_not_modified(self, calc, game_data, player):
        ship, crew = _crewed_ship(player["rosterUnit"], game_data["unitData"])
        before = copy.deepcopy(crew)

        calc.calc_ship_stats(ship, crew)

        assert crew == before


# ── Finding 2: unknown units in a list roster ────────────────────────────


class TestRosterUnknownUnits:
    def test_unknown_units_are_reported_in_one_warning(self, calc, caplog):
        roster = [{"defId": f"NOPE_{i}:SEVEN_STAR", "rarity": 7} for i in range(8)]

        with caplog.at_level(logging.WARNING, logger=StatCalc._LOGGER.name):
            result = calc.calc_roster_stats(roster)

        records = [r for r in caplog.records if r.levelno == logging.WARNING]
        assert len(records) == 1
        message = records[0].getMessage()
        assert "8" in message
        assert "NOPE_0" in message
        assert "NOPE_7" not in message  # only the first few ids are listed
        assert "game data" in message.lower()
        assert all("stats" not in u and "gp" not in u for u in result)

    def test_definition_id_form_is_reported_by_its_def_id(self, calc, caplog):
        roster = [{"definitionId": "NOPE:SEVEN_STAR"}]

        with caplog.at_level(logging.WARNING, logger=StatCalc._LOGGER.name):
            calc.calc_roster_stats(roster)

        assert "NOPE" in caplog.text

    def test_known_roster_logs_nothing(self, calc, player, caplog):
        with caplog.at_level(logging.WARNING, logger=StatCalc._LOGGER.name):
            calc.calc_roster_stats(copy.deepcopy(player["rosterUnit"]))

        assert not [r for r in caplog.records if r.levelno >= logging.WARNING]

    def test_units_without_an_id_are_not_reported(self, calc, caplog):
        with caplog.at_level(logging.WARNING, logger=StatCalc._LOGGER.name):
            calc.calc_roster_stats([{"rarity": 7, "level": 85}])

        assert not caplog.records


# ── Finding 3: StatCalcAsync without game data ───────────────────────────


class TestStatCalcAsyncRequiresGameData:
    @pytest.mark.parametrize("make", [lambda: StatCalcAsync(), lambda: StatCalcAsync(None)], ids=["omitted", "none"])
    def test_missing_game_data_raises_with_a_pointer_to_create(self, make, monkeypatch):
        def no_fetch(*args: Any, **kwargs: Any) -> None:
            raise AssertionError("StatCalcAsync must not fetch game data synchronously")

        monkeypatch.setattr(StatCalc, "_fetch_game_data_from_github", classmethod(no_fetch))

        with pytest.raises(SwgohComlinkValueError, match=r"StatCalcAsync\.create"):
            make()

    def test_with_game_data_still_constructs(self, game_data):
        assert StatCalcAsync(game_data=game_data)._unit_data is game_data["unitData"]
