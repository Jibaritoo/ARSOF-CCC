"""Slice 3 test targets: Threat Assessment.

Fixture text follows the real Tomahawk Strike order's pages 8-10.
"""

from opord.agents.threat_assessment import WARFIGHTING_FUNCTIONS, generate
from opord.models import Paragraph, Tier

PAGES = {
    8: """(U) Composition.
(U) The company opposing our battalion is expected to total 75-90 members and is organized
into three insurgent platoons, loosely organized into five squads of 5-6 personnel each.
(U) Capabilities by Warfighting Functions:
(1) Movement and Maneuver
(U) Enemy morale and cohesion are high. They are proficient in combined arms.
(2) Intelligence
(U) The enemy uses drones to spot for mortar support.
(3) Fires
(U) The enemy has three 82mm mortar tubes within the TF AoI.
""",
    10: """(4) Enemy Most Probable Course of Action. (See Exhibit 3, TAB D, Appendix 1, Annex B).
(U) The purpose of the ENY's operation is to maintain a Pro-FRA government. The ENY will
conduct an area defense anchored around strong points. The ENY's decisive point is the
retention of the government buildings.
d. (U) Friendly Forces.
""",
}


def _by_heading(sections, needle):
    return next((s for s in sections if needle.lower() in s.heading.lower()), None)


# --- extracted ---------------------------------------------------------------


def test_threat_composition_is_extracted_and_cited():
    s = _by_heading(generate(PAGES), "Composition and Strength")

    assert "75-90 members" in s.body
    assert s.tier is Tier.CONFIRMED
    assert any("8" in c for c in s.citations)


def test_stated_warfighting_functions_are_extracted_separately():
    sections = generate(PAGES)

    fires = _by_heading(sections, "Warfighting Function - Fires")
    intel = _by_heading(sections, "Warfighting Function - Intelligence")
    assert "82mm mortar" in fires.body
    assert "drones" in intel.body
    assert "82mm mortar" not in intel.body


def test_all_six_warfighting_functions_appear_even_when_unstated():
    """The sheet expects the threat analysed across all six. A silent
    omission would hide three of them."""
    sections = generate(PAGES)

    for wff in WARFIGHTING_FUNCTIONS:
        assert _by_heading(sections, f"Warfighting Function - {wff}") is not None


def test_unstated_warfighting_function_is_proposed_from_what_the_order_does_state():
    """An order rarely labels the threat's sustainment, but it states
    the caches and resupply that constitute it. Proposed, never
    confirmed, and it says the order did not label it."""
    pages = dict(PAGES)
    pages[8] += chr(10) + "Large cache of class IV and V at the Fayetteville Airport."

    s = _by_heading(generate(pages), "Warfighting Function - Sustainment")

    assert s.tier is Tier.RECOMMENDED
    assert "cache" in s.body.lower()
    assert any("does not label" in w.lower() for w in s.warnings)


def test_a_warfighting_function_with_nothing_to_propose_from_says_so():
    s = _by_heading(generate(PAGES), "Warfighting Function - Sustainment")

    assert "states nothing" in s.body.lower() or any(
        "nothing to propose" in w.lower() for w in s.warnings)


def test_most_probable_coa_is_extracted():
    """The order writes 'Most Probable'; the section is titled MLCOA,
    which is the doctrinal name. See the MLCOA tests below."""
    s = _by_heading(generate(PAGES), "Most Likely Course of Action")

    assert "area defense" in s.body
    assert s.tier is Tier.CONFIRMED


def test_enemy_concept_is_its_own_block_with_its_own_prompts():
    """Block 9 is marked separately from block 8, so purpose and
    decisive point cannot stay buried in the COA narrative."""
    s = _by_heading(generate(PAGES), "Enemy Concept of Operations")

    joined = " ".join(s.prompts).lower()
    assert "decisive point" in joined
    assert "purpose" in joined


# --- developed, with the substitution made visible ---------------------------


def test_most_dangerous_coa_is_proposed_by_departing_from_the_most_likely():
    """The order states no MDCOA, so it is proposed -- RECOMMENDED, never
    confirmed -- by departing from the MLCOA and naming the risk the
    enemy must accept."""
    s = _by_heading(generate(PAGES), "Most Dangerous Course of Action")

    assert s.tier is Tier.RECOMMENDED
    assert s.body.strip()
    assert "risk" in s.body.lower()
    assert any("does not state this" in w.lower() for w in s.warnings)


def test_missing_threat_doctrine_is_stated_on_every_developed_product():
    """The SME's rule: absent enemy doctrine, friendly doctrine stands in
    -- and the student must know they inherited that assumption."""
    sections = generate(PAGES, threat_doctrine_available=False)

    for heading in ("Most Dangerous Course of Action", "High-Value Target List",
                    "Situation Template"):
        s = _by_heading(sections, heading)
        assert any("friendly" in w.lower() and "doctrine" in w.lower() for w in s.warnings), heading


def test_substitution_note_is_absent_when_threat_doctrine_exists():
    s = _by_heading(generate(PAGES, threat_doctrine_available=True),
                    "Most Dangerous Course of Action")

    assert not any("friendly (US Army) doctrine" in w for w in s.warnings)


def test_hptl_states_it_cannot_be_finalised_before_the_plan():
    s = _by_heading(generate(PAGES), "High-Payoff Target List")

    assert any("blue plan" in w.lower() for w in s.warnings)


def test_sittemp_flags_its_weight_and_graphic_penalty():
    s = _by_heading(generate(PAGES), "Situation Template")

    joined = " ".join(s.warnings).lower()
    assert "-10" in joined
    assert "8 points" in joined


def test_everything_lands_in_paragraph_one():
    for s in generate(PAGES):
        assert s.paragraph is Paragraph.SITUATION


# --- MDCOA must carry its full reasoning, not just a scenario ----------------


def _mdcoa_prompts():
    s = _by_heading(generate(PAGES), "Most Dangerous Course of Action")
    return " ".join(s.prompts).lower()


def test_mdcoa_asks_why_the_enemy_would_do_it():
    """Without a motive it is a scenario, not a course of action."""
    assert "why" in _mdcoa_prompts() and "would" in _mdcoa_prompts()


def test_mdcoa_asks_what_makes_it_dangerous_to_both_sides():
    """The danger is two-sided. A COA that savages friendly forces while
    destroying the enemy's ability to continue is a different problem
    than one that costs them little."""
    p = _mdcoa_prompts()
    assert "dangerous" in p
    assert "friendly" in p and "enemy" in p


def test_mdcoa_asks_why_the_enemy_would_reject_it():
    """This is what makes it the riskiest rather than the most likely."""
    p = _mdcoa_prompts()
    assert "not" in p or "reject" in p
    assert "risk" in p


def test_mdcoa_asks_for_the_trigger_so_blue_can_avoid_it():
    """Knowing the trigger is actionable: the friendly plan can avoid
    setting it off."""
    p = _mdcoa_prompts()
    assert "trigger" in p
    assert "avoid" in p


def test_mdcoa_asks_how_it_would_be_identified():
    """Indicators turn the MDCOA into something the collection plan can
    watch for -- concretely a change in composition and disposition."""
    p = _mdcoa_prompts()
    assert "identif" in p or "indicator" in p
    assert "composition" in p and "disposition" in p


def test_most_likely_coa_is_named_as_such():
    """Doctrinally MLCOA; the order writes 'Most Probable'. Both must
    resolve to the same section."""
    s = _by_heading(generate(PAGES), "Most Likely Course of Action")

    assert s is not None
    assert "area defense" in s.body


def test_mlcoa_matches_an_order_that_writes_most_likely():
    pages = dict(PAGES)
    pages[10] = pages[10].replace("Most Probable", "Most Likely")

    s = _by_heading(generate(pages), "Most Likely Course of Action")
    assert s is not None and "area defense" in s.body


def test_a_complete_threat_assessment_carries_all_five_products():
    """The SME was explicit that all of these belong in the product, not
    a subset."""
    sections = generate(PAGES)

    for needle in ("Warfighting Function", "High-Value Target List",
                   "High-Payoff Target List", "Most Likely Course of Action",
                   "Most Dangerous Course of Action"):
        assert _by_heading(sections, needle) is not None, needle
