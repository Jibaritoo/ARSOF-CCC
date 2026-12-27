"""Slice 1O test targets: the FM 1-02.2 symbol construction grammar.

The manual is a rule system, not a catalog -- a unit whose exact symbol
isn't illustrated gets composed from the rules. These tests pin that,
and pin the distinction between glyphs confirmed from the source text
and glyphs that could not be extracted.
"""

import pytest

from taskorg.doctrine.symbols import (
    CONSTRUCTION_STEPS,
    ECHELONS,
    compose_symbol,
    echelon_by_name,
    echelon_for_glyph,
)


def test_bar_glyphs_resolve_to_their_echelons():
    assert echelon_for_glyph("I").name == "company"
    assert echelon_for_glyph("II").name == "battalion"
    assert echelon_for_glyph("X").name == "brigade"
    assert echelon_for_glyph("XXX").name == "corps"


def test_glyph_lookup_is_whitespace_and_case_tolerant():
    assert echelon_for_glyph(" ii ").name == "battalion"


def test_unknown_glyph_returns_none_rather_than_guessing():
    assert echelon_for_glyph("Q") is None


def test_company_size_alternatives_are_reachable_without_displacing_company():
    """Battery and troop share the company bar. The maneuver default is
    company; the others must still be addressable by name rather than
    being lost to the glyph collision."""
    assert echelon_for_glyph("I").name == "company"
    assert echelon_by_name("battery").glyph == "I"
    assert echelon_by_name("troop").glyph == "I"


def test_dot_based_echelons_are_flagged_unconfirmed_with_no_glyph():
    """Crew, team, squad, section and platoon use dot amplifiers drawn
    as images in FM 1-02.2, so their glyphs are not text-extractable.
    Recording a guessed glyph would merge an assumption with cited
    fact."""
    for name in ("crew", "team", "squad", "section", "platoon"):
        e = echelon_by_name(name)
        assert e.glyph_confirmed is False, f"{name} glyph was not extractable from the source"
        assert not e.glyph, f"{name} must carry no invented glyph"


def test_dot_based_echelons_still_carry_their_doctrinal_definition():
    """The definitions extract fine even though the glyphs do not."""
    squad = echelon_by_name("squad")
    assert "fire team" in squad.definition.lower()
    assert squad.definition_source


def test_every_confirmed_echelon_carries_a_citation():
    for e in ECHELONS:
        if e.glyph_confirmed:
            assert e.definition_source, f"{e.name} has a confirmed glyph but no citation"
            assert e.glyph_source


def test_construction_steps_are_the_manuals_five_in_order():
    assert len(CONSTRUCTION_STEPS) == 5
    assert "frame" in CONSTRUCTION_STEPS[0].action.lower()
    assert "main function" in CONSTRUCTION_STEPS[1].action.lower()
    assert "amplifier" in CONSTRUCTION_STEPS[4].action.lower()
    assert all(s.source for s in CONSTRUCTION_STEPS)


def test_composing_a_symbol_returns_components_with_citations():
    spec = compose_symbol(
        main_function="infantry",
        echelon="battalion",
        designation="4-23 IN",
    )

    assert spec.echelon.glyph == "II"
    assert spec.designation == "4-23 IN"
    assert spec.citations, "a composed symbol must be able to show its sources"


def test_composing_works_for_a_unit_the_manual_does_not_illustrate():
    """The plug-and-play requirement: the grammar composes a symbol for
    a combination the manual never pictures, rather than failing."""
    spec = compose_symbol(
        main_function="civil affairs",
        echelon="team",
        designation="CA 251",
    )

    assert spec.main_function == "civil affairs"
    assert spec.echelon.name == "team"
    assert spec.designation == "CA 251"


def test_composing_surfaces_an_unconfirmed_echelon_glyph():
    """A composed symbol whose echelon glyph was never confirmed must
    say so, not present it as doctrine."""
    spec = compose_symbol(main_function="civil affairs", echelon="team", designation="CA 251")

    assert spec.echelon.glyph_confirmed is False
    assert any("not" in w.lower() and "confirm" in w.lower() for w in spec.warnings)


def test_composing_with_an_unknown_echelon_raises_rather_than_inventing():
    with pytest.raises(ValueError):
        compose_symbol(main_function="infantry", echelon="legion", designation="X")


# --- main function inventory (Table 2-7) ------------------------------------

from pathlib import Path

from taskorg.doctrine.symbols import MAIN_FUNCTIONS, main_function_by_name

ASSETS = Path(__file__).parent.parent / "taskorg" / "doctrine" / "symbol_assets"


def test_pictorial_main_function_points_at_an_asset_that_exists():
    inf = main_function_by_name("infantry")
    assert inf.asset
    assert (ASSETS / inf.asset).exists(), "the cropped artwork must be committed alongside the entry"


def test_lettered_main_functions_carry_letters_not_artwork():
    """Civil affairs and military police are drawn as letters inside the
    frame, not as pictures. A renderer must handle both kinds."""
    ca = main_function_by_name("civil affairs")
    assert ca.is_lettered
    assert ca.letters == "CA"
    assert ca.asset is None

    mp = main_function_by_name("military police")
    assert mp.letters == "MP"


def test_every_main_function_has_exactly_one_representation():
    for m in MAIN_FUNCTIONS:
        assert bool(m.asset) != bool(m.letters), f"{m.name} must be pictorial or lettered, not both"


def test_every_main_function_cites_its_table_and_page():
    for m in MAIN_FUNCTIONS:
        assert "Table 2-7" in m.source
        assert str(m.page) in m.source


def test_unknown_main_function_returns_none():
    assert main_function_by_name("space marines") is None


def test_branches_from_the_tomahawk_order_are_covered():
    for name in ("infantry", "engineer", "civil affairs", "psychological operations",
                 "field artillery", "mortar", "reconnaissance"):
        assert main_function_by_name(name) is not None, f"{name} appears in the order"
