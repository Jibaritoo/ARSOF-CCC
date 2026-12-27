"""Slice 5 test targets: the WARNO distils, it does not author."""

from opord.agents.warning_order import WARNO_ITEMS, generate, render_markdown
from opord.models import OPORDSection, Paragraph, Tier


def _confirmed(heading, body, para=Paragraph.SITUATION, cites=("BN OPORD, page 7",)):
    return OPORDSection(paragraph=para, heading=heading, body=body,
                        tier=Tier.CONFIRMED, citations=list(cites))


def _pending(heading, para=Paragraph.MISSION):
    return OPORDSection(paragraph=para, heading=heading, tier=Tier.COMMANDER_INPUT,
                        prompts=["WHO / WHAT / WHEN / WHERE / WHY"])


def _by_heading(sections, needle):
    return next((s for s in sections if needle.lower() in s.heading.lower()), None)


DRAFT = [
    _confirmed("Enemy Forces - General Enemy Situation",
               "The FRA conducted a well-coordinated attack in downtown Fayetteville."),
    _confirmed("Area of Operations", "The AO includes downtown Fayetteville."),
    _confirmed("Battalion's Tasks to A/4-23", "7- Seize OBJ BEARS",
               para=Paragraph.MISSION, cites=("BN OPORD, page 13",)),
    _confirmed("Sustainment", "Refer to Annex F.", para=Paragraph.SUSTAINMENT,
               cites=("BN OPORD, page 17",)),
    _confirmed("Command and Signal", "Command Group at ATK JETS.",
               para=Paragraph.COMMAND_AND_SIGNAL, cites=("BN OPORD, page 17",)),
]


# --- it produces the sheet's six sub-items ----------------------------------


def test_all_six_warno_items_are_produced():
    sections = generate(DRAFT)

    assert len(sections) == len(WARNO_ITEMS) == 6
    for item in WARNO_ITEMS:
        assert _by_heading(sections, item.heading) is not None


# --- it distils rather than authors -----------------------------------------


def test_it_introduces_no_fact_absent_from_its_input():
    """A WARNO that can invent is a WARNO that can contradict the order."""
    source_text = " ".join(s.body for s in DRAFT).lower()

    for s in generate(DRAFT):
        if s.tier is Tier.COMMANDER_INPUT:
            continue
        for sentence in s.body.split(": ", 1)[1:]:
            fragment = sentence.strip(" .[]").lower()[:40]
            if fragment:
                assert fragment in source_text, f"invented: {fragment!r}"


def test_citations_propagate_from_the_source_section():
    s = _by_heading(generate(DRAFT), "General Situation")

    assert any("page 7" in c for c in s.citations)


def test_general_situation_distils_from_enemy_and_terrain():
    s = _by_heading(generate(DRAFT), "General Situation")

    assert "FRA" in s.body
    assert s.tier is Tier.CONFIRMED


def test_sustainment_and_command_distil_from_their_paragraphs():
    sections = generate(DRAFT)

    assert "Annex F" in _by_heading(sections, "Sustainment").body
    assert "ATK JETS" in _by_heading(sections, "Command and Signal").body


# --- it distils from the right paragraph ------------------------------------


ENEMY_SUSTAINMENT = _confirmed("Threat Warfighting Function - Sustainment",
                               "Logistics node at the airport.")


def test_enemy_sustainment_never_appears_as_the_companys_own():
    """Paragraph 1 describes the enemy's sustainment; the WARNO's
    Sustainment line is the company's, from Paragraph 4."""
    s = _by_heading(generate([ENEMY_SUSTAINMENT] + DRAFT), "Sustainment")

    assert "Annex F" in s.body
    assert "airport" not in s.body
    assert "Threat" not in s.body


def test_enemy_sustainment_alone_does_not_satisfy_the_sustainment_line():
    s = _by_heading(generate([ENEMY_SUSTAINMENT]), "Sustainment")

    assert s.tier is Tier.COMMANDER_INPUT
    assert s.body == ""


# --- it cannot distil what has not been written -----------------------------


def test_an_unwritten_source_names_the_prerequisite():
    """A WARNO that looks issued while its mission line is blank is the
    worst available outcome."""
    draft = DRAFT + [_pending("Company Mission Statement")]

    s = _by_heading(generate(draft), "Tentative Mission")

    assert "Seize OBJ BEARS" in s.body or s.tier is Tier.COMMANDER_INPUT


def test_execution_states_its_dependency_when_nothing_is_written():
    s = _by_heading(generate(DRAFT), "Execution")

    assert s.tier is Tier.COMMANDER_INPUT
    assert s.body == ""
    assert any("cannot be distilled" in w.lower() for w in s.warnings)


def test_an_empty_draft_produces_prerequisites_not_silence():
    sections = generate([])

    assert len(sections) == 6
    for s in sections:
        assert s.tier is Tier.COMMANDER_INPUT
        assert s.warnings or s.prompts


def test_partly_derived_item_flags_what_is_still_unwritten():
    draft = DRAFT + [_pending("Company Mission Statement")]

    s = _by_heading(generate(draft), "Tentative Mission")
    if s.tier is not Tier.COMMANDER_INPUT:
        assert any("still unwritten" in w.lower() for w in s.warnings)


# --- rendering ---------------------------------------------------------------


def test_rendered_warno_states_that_it_adds_nothing():
    text = render_markdown(generate(DRAFT), "A/4-23")

    assert "WARNING ORDER" in text
    assert "introduces no fact" in text.lower()
