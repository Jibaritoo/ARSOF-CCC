"""Slice 1H test targets: common-knowledge typical capability lookup.

This module is advisory/general-knowledge, distinct from the cited
doctrine templates in unit_templates.py -- these tests check the
lookup behaves sensibly and, critically, that it never fabricates a
result for units it doesn't recognize.
"""

from taskorg.doctrine.common_capabilities import suggest_typical_capabilities


def test_engineer_squad_suggests_breaching_capability():
    result = suggest_typical_capabilities("Engineer Squad, 12th EN")
    assert any("breach" in c.lower() or "demolition" in c.lower() for c in result)


def test_scout_platoon_suggests_observation_capability():
    result = suggest_typical_capabilities("Scout Platoon, HHC/1-23 IN")
    assert any("observation" in c.lower() or "optics" in c.lower() for c in result)


def test_sniper_section_suggests_precision_rifle_capability():
    result = suggest_typical_capabilities("Sniper Section")
    assert any("precision" in c.lower() or "rifle" in c.lower() for c in result)


def test_mortar_platoon_suggests_mortar_capability():
    result = suggest_typical_capabilities("Mortar Platoon, HHC")
    assert any("mortar" in c.lower() for c in result)


def test_uas_element_suggests_aerial_reconnaissance():
    result = suggest_typical_capabilities("UAS Section")
    assert any("aerial" in c.lower() or "unmanned" in c.lower() for c in result)


def test_eod_team_suggests_disposal_capability():
    result = suggest_typical_capabilities("EOD Team 3")
    assert any("disposal" in c.lower() or "ordnance" in c.lower() for c in result)


def test_unrecognized_unit_type_returns_empty_not_a_guess():
    """A generic infantry platoon has no niche capability to suggest --
    must return an empty list, not fabricate something."""
    result = suggest_typical_capabilities("2nd Platoon, A/1-23 IN")
    assert result == []


def test_generic_line_company_returns_empty():
    result = suggest_typical_capabilities("C/1-23 IN")
    assert result == []


def test_lookup_is_case_insensitive():
    result_upper = suggest_typical_capabilities("ENGINEER SQUAD")
    result_lower = suggest_typical_capabilities("engineer squad")
    assert result_upper == result_lower
    assert result_upper != []


def test_military_police_short_form_is_matched_as_whole_word():
    """'MP' should match as a whole word, not as a substring of an
    unrelated longer word."""
    result = suggest_typical_capabilities("MP Squad")
    assert any("detainee" in c.lower() or "route security" in c.lower() for c in result)

    # A word that happens to contain "mp" but isn't Military Police
    # shouldn't accidentally match.
    result_unrelated = suggest_typical_capabilities("Camp Support Element")
    assert result_unrelated == []


def test_armor_branch_abbreviation_suggests_tank_capability():
    """An attached armor platoon named with the standard Army 'AR'
    branch abbreviation (e.g. '1st Platoon, D/1-23 AR') should still
    get a typical-capability suggestion, not silently nothing just
    because 'Armor' isn't spelled out."""
    result = suggest_typical_capabilities("1st Platoon, D/1-23 AR")
    assert any("tank" in c.lower() or "armored" in c.lower() for c in result)


def test_cavalry_abbreviation_suggests_reconnaissance_capability():
    result = suggest_typical_capabilities("Troop A, 1-4 CAV")
    assert any("reconnaissance" in c.lower() or "security" in c.lower() for c in result)


def test_engineer_branch_abbreviation_suggests_breaching_capability():
    """Real orders designate engineers by the 'EN' branch abbreviation
    (e.g. '12 EN Squad 1/A' in the Tomahawk Strike order) far more
    often than they spell out 'Engineer'. Same defect class as the
    already-fixed 'AR' gap."""
    result = suggest_typical_capabilities("12 EN Squad 1/A")
    assert any("breach" in c.lower() or "demolition" in c.lower() for c in result)


def test_civil_affairs_abbreviation_suggests_liaison_capability():
    """'CA Team 251' (Tomahawk Strike order) must resolve the same way
    the spelled-out 'Civil Affairs' does."""
    result = suggest_typical_capabilities("CA Team 251")
    assert any("civil" in c.lower() or "liaison" in c.lower() for c in result)


def test_branch_abbreviations_match_whole_words_only():
    """A word that merely contains a branch abbreviation must not
    match it -- the same whole-word discipline already proven for 'MP'
    vs. 'Camp'."""
    assert suggest_typical_capabilities("Enabler Section") == []
    assert suggest_typical_capabilities("Cache Recovery Element") == []
