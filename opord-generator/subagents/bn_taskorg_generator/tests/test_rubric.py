"""Slice 6 test targets: rubric compliance as a flagger, never a scorer."""

from opord.models import CompanyOPORD, OPORDSection, Paragraph, Tier
from opord.rubric import (
    BLOCKS,
    NO_GO_CONDITIONS,
    REQUIRED_GRAPHICS,
    check,
    render_report,
)


def _order(headings, graphics=()):
    o = CompanyOPORD(company_name="A/4-23", graphics=list(graphics))
    for h in headings:
        o.add(OPORDSection(paragraph=Paragraph.SITUATION, heading=h, body="x", tier=Tier.TYPICAL))
    return o


def test_the_sheet_has_its_eighteen_graded_blocks():
    assert len(BLOCKS) == 18
    assert BLOCKS[0].number == 1 and BLOCKS[-1].number == 18


def test_scheme_of_maneuver_is_the_heaviest_block():
    """17 points on the sheet -- more than any other, which is why the
    tool must not write it for the student."""
    som = next(b for b in BLOCKS if b.number == 15)
    assert som.points == "17"


def test_every_block_cites_the_sheet():
    for b in BLOCKS:
        assert "NOV23" in b.source and str(b.number) in b.source


def test_a_matching_heading_marks_a_block_present():
    report = check(_order(["Weather Analysis"]))

    assert any(b.number == 5 for b in report.present)


def test_an_absent_block_is_reported_missing():
    report = check(_order(["Weather Analysis"]))

    assert any(b.number == 15 for b in report.missing), "scheme of maneuver was never addressed"


def test_missing_required_graphics_are_listed():
    report = check(_order(["Weather Analysis"], graphics=["GTAO"]))

    assert "GTAO" in report.present_graphics
    assert "SOSRA" in report.missing_graphics
    assert len(report.missing_graphics) == len(REQUIRED_GRAPHICS) - 1


def test_report_never_produces_a_score():
    """Grading is fractional and subjective and stays with the
    instructor. A number here would invent precision the instrument
    does not have."""
    report = check(_order(["Weather Analysis"]))

    assert report.is_scored is False
    text = render_report(report).lower()
    assert "not a score" in text


def test_report_states_the_graphic_penalty_and_no_go_conditions():
    text = render_report(check(_order([])))

    assert "-10 points each" in text
    assert "-31" in text
    for c in NO_GO_CONDITIONS:
        assert c.split()[0].lower() in text.lower()


def test_report_lists_missing_blocks_for_the_student():
    text = render_report(check(_order(["Weather Analysis"])))

    assert "Missing" in text
    assert "Scheme of Movement and Maneuver" in text


def test_no_go_conditions_are_left_to_instructor_judgment():
    text = render_report(check(_order([])))

    assert "instructor judgment" in text.lower()


def test_a_threat_section_does_not_satisfy_a_friendly_paragraph_block():
    """Regression: 'Threat Warfighting Function - Sustainment' lives in
    Para 1 and marked block 16 (Sustainment, Para 4) present, which
    would tell a student their Para 4 was done when it did not exist."""
    o = CompanyOPORD(company_name="A/4-23")
    o.add(OPORDSection(paragraph=Paragraph.SITUATION,
                       heading="Threat Warfighting Function - Sustainment",
                       body="x", tier=Tier.TYPICAL))
    o.add(OPORDSection(paragraph=Paragraph.SITUATION,
                       heading="Threat Warfighting Function - Command and Control",
                       body="x", tier=Tier.TYPICAL))

    report = check(o)

    assert any(b.number == 16 for b in report.missing), "Para 4 was never written"
    assert any(b.number == 17 for b in report.missing), "Para 5 was never written"


def test_a_block_is_satisfied_by_a_section_in_its_own_paragraph():
    o = CompanyOPORD(company_name="A/4-23")
    o.add(OPORDSection(paragraph=Paragraph.SUSTAINMENT, heading="Sustainment Plan",
                       body="x", tier=Tier.TYPICAL))

    assert any(b.number == 16 for b in check(o).present)


def test_an_empty_commander_input_section_is_pending_not_addressed():
    """Counting an empty prompt list as addressed told a student their
    17-point scheme of maneuver was done. That is the opposite of what a
    gap-finder is for."""
    o = CompanyOPORD(company_name="A/4-23")
    o.add(OPORDSection(paragraph=Paragraph.EXECUTION,
                       heading="Scheme of Movement and Maneuver",
                       tier=Tier.COMMANDER_INPUT, prompts=["Scheme by phase"]))

    report = check(o)

    assert any(b.number == 15 for b in report.pending)
    assert not any(b.number == 15 for b in report.present)


def test_a_section_with_content_is_present_not_pending():
    o = CompanyOPORD(company_name="A/4-23")
    o.add(OPORDSection(paragraph=Paragraph.EXECUTION,
                       heading="Scheme of Movement and Maneuver",
                       body="1st PLT seizes OBJ BEARS.", tier=Tier.RECOMMENDED))

    assert any(b.number == 15 for b in check(o).present)


def test_the_warno_is_visible_to_block_one():
    o = CompanyOPORD(company_name="A/4-23")
    o.warno = [OPORDSection(paragraph=Paragraph.SITUATION, heading="WARNO - General Situation",
                            body="The FRA attacked downtown.", tier=Tier.RECOMMENDED)]

    assert any(b.number == 1 for b in check(o).present)


def test_the_report_separates_pending_from_missing():
    o = CompanyOPORD(company_name="A/4-23")
    o.add(OPORDSection(paragraph=Paragraph.EXECUTION,
                       heading="Scheme of Movement and Maneuver",
                       tier=Tier.COMMANDER_INPUT, prompts=["Scheme by phase"]))

    text = render_report(check(o))
    assert "Awaiting your input" in text


def test_battalion_context_does_not_satisfy_a_company_block():
    """Blue Plan extracts the battalion's intent and scheme as material
    to reason from. Counting them marked blocks 13 and 15 complete while
    the company's own were still empty."""
    o = CompanyOPORD(company_name="A/4-23")
    o.add(OPORDSection(paragraph=Paragraph.EXECUTION, heading="Battalion Commander's Intent",
                       body="Restore the FPG to power.", tier=Tier.TYPICAL))
    o.add(OPORDSection(paragraph=Paragraph.EXECUTION, heading="Company Commander's Intent",
                       tier=Tier.COMMANDER_INPUT, prompts=["Expanded purpose"]))

    report = check(o)

    assert any(b.number == 13 for b in report.pending)
    assert not any(b.number == 13 for b in report.present)
