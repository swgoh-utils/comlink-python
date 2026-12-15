"""Regression tests for a batch of helper bugs: omicron readers, markup closers, Conquest stamina, GAC event
lookup, the ``OMICRON_MODE`` table and upgrade-cost enum and quantity reading."""

from __future__ import annotations

import time
from typing import Any

import pytest

from swgoh_comlink import SwgohComlink, SwgohComlinkAsync
from swgoh_comlink.exceptions import SwgohComlinkValueError
from swgoh_comlink.helpers import (
    OMICRON_MODE,
    async_get_current_gac_event,
    calc_current_stamina,
    get_current_gac_event,
    get_omicron_breakdown,
    get_omicron_skill_tier,
    get_omicron_skills,
    get_relic_promotion_costs,
    get_tw_omicrons,
    get_unit_from_skill,
    is_omicron_skill,
    parse_swgoh_string,
    sum_upgrade_costs,
)
from swgoh_comlink.helpers._omicron import _OMICRON_MODES
from tests.http_mock import HTTPMock

URL = "http://localhost:3000"

# ── Fix 1: omicron readers ────────────────────────────────────────────────


def test_omicron_skill_tier_tolerates_tiers_without_the_flag():
    # The service leaves out a false flag, so most tiers carry no isOmicronTier at all.
    assert get_omicron_skill_tier({"tier": [{}, {"isOmicronTier": True}]}) == 1


def test_omicron_skill_tier_keeps_its_results_for_complete_tiers():
    skill = {"tier": [{"isOmicronTier": False}, {"isOmicronTier": False}, {"isOmicronTier": True}]}
    assert get_omicron_skill_tier(skill) == 2
    assert get_omicron_skill_tier({"tier": [{"isOmicronTier": False}]}) is None
    assert get_omicron_skill_tier({"tier": []}) is None


def test_omicron_skills_missing_mode_does_not_raise_and_counts_as_default():
    assert get_omicron_skills([{"id": "x"}], 8) == []
    assert get_omicron_skills([{"id": "x"}], 0) == [{"id": "x"}]


@pytest.mark.parametrize("mode", ["TERRITORY_WAR_OMICRON", "OMICRONMODE_TERRITORYWAROMICRON", 8, "8"])
def test_omicron_skills_read_every_spelling_of_the_mode(mode: Any):
    skill = {"id": "x", "omicronMode": mode}
    assert get_omicron_skills([skill], 8) == [skill]
    assert get_tw_omicrons([skill]) == [skill]
    assert get_omicron_skills([skill], [7, 8]) == [skill]
    assert get_omicron_skills([skill], 9) == []


def test_omicron_skills_filter_numeric_modes_as_before():
    skills = [{"id": "a", "omicronMode": 8}, {"id": "b", "omicronMode": 9}, {"id": "c", "omicronMode": 1}]
    assert get_omicron_skills(skills, 8) == [skills[0]]
    assert get_omicron_skills(skills, [8, 9]) == skills[:2]
    assert get_tw_omicrons(skills) == [skills[0]]


@pytest.mark.parametrize("requested", [8, [8], ["TERRITORY_WAR_OMICRON"], ["OMICRONMODE_TERRITORYWAROMICRON"], ["8"]])
@pytest.mark.parametrize("stored", [8, "8", "TERRITORY_WAR_OMICRON", "OMICRONMODE_TERRITORYWAROMICRON"])
def test_omicron_skills_match_a_mode_requested_by_number_or_by_name(requested: Any, stored: Any):
    # A caller filtering enums=True data passes the mode names; they must keep selecting the same skills.
    skills = [{"id": "tw", "omicronMode": stored}, {"id": "tb", "omicronMode": 7}, {"id": "none"}]
    assert [skill["id"] for skill in get_omicron_skills(skills, requested)] == ["tw"]


def test_omicron_skills_keep_matching_a_mode_name_this_version_does_not_know():
    skills = [{"id": "new", "omicronMode": "NEW_EVENT_OMICRON"}, {"id": "tw", "omicronMode": 8}]
    assert [skill["id"] for skill in get_omicron_skills(skills, ["NEW_EVENT_OMICRON"])] == ["new"]


def test_omicron_skills_compare_a_request_that_is_not_a_name_as_given():
    skills = [
        {"id": "default"},
        {"id": "zero", "omicronMode": 0},
        {"id": "all", "omicronMode": 1},
        {"id": "tw", "omicronMode": 8},
    ]

    def ids(requested: Any) -> list[str]:
        return [skill["id"] for skill in get_omicron_skills(skills, requested)]

    # An unreadable request selects nothing; it must never be read as mode 0.
    assert ids([None]) == ids([[8]]) == ids([{"a": 1}]) == []
    # Values equal to a mode number keep matching it.
    assert ids(True) == ids([True]) == ["all"]
    assert ids([8.0]) == ["tw"]
    assert ids([]) == []
    assert ids([0]) == ["default", "zero"]


def test_is_omicron_skill_skips_skills_without_an_id():
    omicrons = [{"tier": [{}, {"isOmicronTier": True}]}, {"id": "x", "tier": [{}, {"isOmicronTier": True}]}]
    assert is_omicron_skill(omicrons, "x", 1) is True
    assert is_omicron_skill(omicrons, "y", 1) is False


def test_is_omicron_skill_keeps_its_results():
    omicrons = [{"id": "x", "tier": [{"isOmicronTier": False}, {"isOmicronTier": True}]}]
    assert is_omicron_skill(omicrons, "x", 1) is True
    assert is_omicron_skill(omicrons, "x", 0) is False
    assert is_omicron_skill(omicrons, roster_unit_skill={"id": "x", "tier": 1}) is True


# ── Fix 2: get_unit_from_skill ────────────────────────────────────────────


def _unit(base_id: str, *skills: str, playable: bool = True, **extra: Any) -> dict[str, Any]:
    return {
        "baseId": base_id,
        "nameKey": f"{base_id}_NAME",
        "rarity": 7 if playable else 1,
        "obtainable": playable,
        "obtainableTime": "0",
        "skillReference": [{"skillId": skill} for skill in skills],
        **extra,
    }


def test_get_unit_from_skill_prefers_the_playable_unit_over_a_pve_mirror():
    units = [_unit("PVE_X", "s1", playable=False), _unit("X", "s1")]

    assert get_unit_from_skill(units, "s1") == ("X", "X_NAME")
    # get_omicron_breakdown resolves the same skill to the same unit.
    skills = [{"id": "s1", "tier": [{"isOmicronTier": True}]}]
    breakdown = get_omicron_breakdown([], skills, units)
    assert breakdown["modes"][0]["skills"][0]["unit_base_id"] == "X"


def test_get_unit_from_skill_matches_the_skill_id_only():
    units = [_unit("A", "s0", nameKey="s1"), _unit("B", "s1")]

    assert get_unit_from_skill(units, "s1") == ("B", "B_NAME")
    assert get_unit_from_skill([_unit("A", "s0")], "A") is None
    assert get_unit_from_skill([_unit("A", "s0")], "A_NAME") is None


def test_get_unit_from_skill_keeps_its_results_for_one_matching_unit():
    units = [_unit("A", "a1", "a2"), _unit("B", "b1")]

    assert get_unit_from_skill(units, "b1") == ("B", "B_NAME")
    assert get_unit_from_skill(units, "a2") == ("A", "A_NAME")
    assert get_unit_from_skill(units, "nope") is None
    assert get_unit_from_skill([{"baseId": "Z"}], "a1") is None


def test_get_unit_from_skill_still_finds_a_skill_only_a_pve_unit_references():
    assert get_unit_from_skill([_unit("PVE_X", "s1", playable=False)], "s1") == ("PVE_X", "PVE_X_NAME")


# ── Fix 3: unopened closing markup ────────────────────────────────────────


@pytest.mark.parametrize(
    ("text", "web", "discord"),
    [
        ("a[/b]b[/sub]c", "<p>abc</p>", "abc"),
        ("a[/b]b", "<p>ab</p>", "ab"),
        ("a[/i]b[/u]c[/s]d", "<p>abcd</p>", "abcd"),
        ("a[/sup]b[/sub]c", "<p>abc</p>", "abc"),
        ("a[/b]b[b]c[/b]d[/b]", "<p>ab<b>c</b>d</p>", "ab**c**d"),
    ],
)
def test_closers_with_nothing_open_emit_nothing(text: str, web: str, discord: str):
    assert parse_swgoh_string(text, "web") == web
    assert parse_swgoh_string(text, "discord") == discord


def test_scale_closer_with_nothing_open_emits_nothing():
    assert parse_swgoh_string("a[/y]b", "web") == "<p>ab</p>"
    assert parse_swgoh_string("a[/y]b", "discord") == "ab"


@pytest.mark.parametrize(
    ("text", "web", "discord", "terminal"),
    [
        (
            "[b]a[/b] [i]b[/i] [u]c[/u] [s]d[/s]",
            "<p><b>a</b> <em>b</em> <u>c</u> <s>d</s></p>",
            "**a** *b* __c__ ~~d~~",
            "\x1b[1ma\x1b[22m \x1b[3mb\x1b[23m \x1b[4mc\x1b[24m \x1b[9md\x1b[29m",
        ),
        ("[b][b]a[/b]b[/b]", "<p><b><b>a</b>b</b></p>", "****a**b**", "\x1b[1m\x1b[1mab\x1b[22m"),
    ],
)
def test_well_formed_styles_are_unchanged(text: str, web: str, discord: str, terminal: str):
    assert parse_swgoh_string(text, "web") == web
    assert parse_swgoh_string(text, "discord") == discord
    assert parse_swgoh_string(text, "terminal") == terminal


def test_well_formed_sub_sup_and_scale_are_unchanged():
    assert parse_swgoh_string("H[sub]2[/sub]O x[sup]2[/sup]", "web") == "<p>H<sub>2</sub>O x<sup>2</sup></p>"
    assert parse_swgoh_string("[sub]1[/sub][sub]2[/sub]", "web") == "<p><sub>1</sub><sub>2</sub></p>"
    assert parse_swgoh_string("H[sub]2[/sub]O", "discord") == "H2O"
    assert parse_swgoh_string("[y=2]x[/y]", "web") == '<p><span style="font-size:2em">x</span></p>'


def test_terminal_output_is_unchanged_for_unopened_closers():
    assert parse_swgoh_string("a[/b]b", "terminal") == "a\x1b[22mb"


# ── Fix 4: calc_current_stamina ───────────────────────────────────────────


@pytest.mark.parametrize(
    "unit",
    [
        {"remainingStamina": "abc", "lastRefreshTime": "1790164800"},
        {"remainingStamina": 50, "lastRefreshTime": "soon"},
        {"remainingStamina": [1], "lastRefreshTime": 1},
        {"remainingStamina": 50, "lastRefreshTime": {}},
        {"remainingStamina": "1.5", "lastRefreshTime": 1},
    ],
)
def test_calc_current_stamina_rejects_unreadable_numbers_with_the_library_error(unit: dict[str, Any]):
    with pytest.raises(SwgohComlinkValueError):
        calc_current_stamina(unit)


@pytest.mark.parametrize("pass_plus", [False, True])
def test_calc_current_stamina_counts_no_regeneration_for_a_refresh_time_ahead_of_the_clock(pass_plus: bool):
    """As calc_stamina_full_time does: a clock running ahead is not negative regeneration."""
    ahead = int(time.time()) + 10 * 60 * 60
    assert calc_current_stamina({"remainingStamina": 40, "lastRefreshTime": ahead}, pass_plus) == 40


def test_calc_current_stamina_valid_input_is_unchanged():
    now = int(time.time())
    assert calc_current_stamina({"remainingStamina": 40, "lastRefreshTime": now}) == 40
    assert calc_current_stamina({"remainingStamina": "40", "lastRefreshTime": str(now)}) == 40
    assert calc_current_stamina({"remainingStamina": 40, "lastRefreshTime": now - 30 * 60 * 10}) == 50
    assert calc_current_stamina({"remainingStamina": 99, "lastRefreshTime": now - 86400}) == 100
    with pytest.raises(SwgohComlinkValueError):
        calc_current_stamina({"remainingStamina": 40})


# ── Fix 5: get_current_gac_event ──────────────────────────────────────────

_GAC_EVENT = {"id": "GAC_SEASON", "type": 10, "instance": [{"id": "I1"}]}


@pytest.mark.parametrize("variant", ["sync", "async", "async-twin"])
async def test_current_gac_event_skips_events_without_a_type(http_mock: HTTPMock, variant: str):
    http_mock.add_response(json={"gameEvent": [{"id": "no-type"}, {"type": None}, _GAC_EVENT]})
    if variant == "sync":
        with SwgohComlink(url=URL) as client:
            assert get_current_gac_event(client) == _GAC_EVENT
        return
    async with SwgohComlinkAsync(url=URL) as async_client:
        if variant == "async":
            assert await get_current_gac_event(async_client) == _GAC_EVENT
        else:
            assert await async_get_current_gac_event(async_client) == _GAC_EVENT


def test_current_gac_event_reads_a_numeric_string_and_reports_none_found(http_mock: HTTPMock):
    http_mock.add_response(json={"gameEvent": [{"type": 5}, {"type": "10", "id": "g"}]})
    with SwgohComlink(url=URL) as client:
        assert get_current_gac_event(client) == {"type": "10", "id": "g"}

    http_mock.add_response(json={"gameEvent": [{"id": "no-type"}, {"type": 5}]})
    with SwgohComlink(url=URL) as client, pytest.raises(SwgohComlinkValueError, match="No active GAC"):
        get_current_gac_event(client)


@pytest.mark.parametrize("event_type", ["TERRITORY_TOURNAMENT_EVENT", "GAMEEVENTTYPE_TERRITORYTOURNAMENTEVENT"])
def test_current_gac_event_reads_the_enum_name(http_mock: HTTPMock, event_type: str):
    # enums=True sends the GameEventType member name instead of 10.
    event = {"id": "GAC_SEASON", "type": event_type}
    http_mock.add_response(json={"gameEvent": [{"type": "SEASON"}, {"type": "CONQUEST_EVENT"}, event]})
    with SwgohComlink(url=URL) as client:
        assert get_current_gac_event(client) == event


def test_current_gac_event_ignores_other_event_type_names(http_mock: HTTPMock):
    http_mock.add_response(json={"gameEvent": [{"type": "SEASON"}, {"type": "TERRITORY_WAR_EVENT"}, {"type": True}]})
    with SwgohComlink(url=URL) as client, pytest.raises(SwgohComlinkValueError, match="No active GAC"):
        get_current_gac_event(client)


# ── Fix 6: OMICRON_MODE ───────────────────────────────────────────────────


def test_omicron_mode_table_covers_every_omicron_mode():
    assert set(OMICRON_MODE) == set(_OMICRON_MODES.values())


def test_omicron_mode_keeps_its_existing_labels():
    existing = {
        0: "Default",
        1: "ALL",
        4: "Raid",
        7: "TB",
        8: "TW",
        9: "GAC",
        11: "Conquest",
        12: "Galactic Challenge",
        14: "GAC (3v3)",
        15: "GAC (5v5)",
    }
    assert {mode: OMICRON_MODE[mode] for mode in existing} == existing
    assert len(set(OMICRON_MODE.values())) == len(OMICRON_MODE)


# ── Fix 7: upgrade costs ──────────────────────────────────────────────────


def _relic_inputs(ingredients: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    tables = [{"id": "relic_promotion_table", "row": [{"key": "TIER_01", "value": "R1"}]}]
    return tables, [{"id": "R1", "ingredients": ingredients}]


def _ingredient(kind: Any, item_id: str, quantity: Any) -> dict[str, Any]:
    ingredient: dict[str, Any] = {"id": item_id, "type": kind}
    if quantity is not None:
        ingredient["minQuantity"] = ingredient["maxQuantity"] = quantity
    return ingredient


@pytest.mark.parametrize(
    ("currency", "material"),
    [
        pytest.param(3, 7, id="numbers"),
        pytest.param("CURRENCY", "MATERIAL", id="bare-names"),
        pytest.param("ITEMTYPE_CURRENCY", "ITEMTYPE_MATERIAL", id="type-prefixed-names"),
        pytest.param("3", "7", id="numeric-strings"),
    ],
)
def test_relic_costs_read_every_spelling_of_the_item_type(currency: Any, material: Any):
    tables, recipes = _relic_inputs([_ingredient(currency, "GRIND", 10000), _ingredient(material, "SCV_001", 40)])

    [relic] = get_relic_promotion_costs(tables, recipes)

    assert relic["cost"] == {"credits": 10000, "ship_credits": 0, "materials": {"SCV_001": 40}, "equipment": {}}


def test_relic_costs_still_reject_an_unsupported_type_and_currency():
    tables, recipes = _relic_inputs([_ingredient("ITEMTYPE_XP", "XP", 1)])
    with pytest.raises(SwgohComlinkValueError, match="unsupported type"):
        get_relic_promotion_costs(tables, recipes)

    tables, recipes = _relic_inputs([_ingredient("ITEMTYPE_CURRENCY", "CRYSTAL", 1)])
    with pytest.raises(SwgohComlinkValueError, match="unsupported currency"):
        get_relic_promotion_costs(tables, recipes)


def test_recipe_quantity_that_is_not_a_number_raises_the_library_error():
    tables, recipes = _relic_inputs([_ingredient("MATERIAL", "SCV_001", "lots")])
    with pytest.raises(SwgohComlinkValueError, match="not a whole number"):
        get_relic_promotion_costs(tables, recipes)


def test_recipe_quantity_that_is_absent_is_zero():
    tables, recipes = _relic_inputs([_ingredient("CURRENCY", "GRIND", None), _ingredient("MATERIAL", "SCV_001", None)])

    [relic] = get_relic_promotion_costs(tables, recipes)

    assert relic["cost"] == {"credits": 0, "ship_credits": 0, "materials": {"SCV_001": 0}, "equipment": {}}


def test_sum_upgrade_costs_quantities():
    total = sum_upgrade_costs(
        [
            {"credits": "10", "materials": {"M": "2"}},
            {"credits": None, "ship_credits": 5, "equipment": {"E": 1}},
            {"materials": {"M": 3}},
        ]
    )
    assert total == {"credits": 10, "ship_credits": 5, "materials": {"M": 5}, "equipment": {"E": 1}}

    for bad in ({"credits": "many"}, {"ship_credits": "many"}, {"materials": {"M": "many"}}):
        with pytest.raises(SwgohComlinkValueError):
            sum_upgrade_costs([bad])
