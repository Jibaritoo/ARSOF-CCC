"""Slice 0 test targets: the OPORD document model, pipeline and assembly."""

import pytest

from opord.assembly import assemble_markdown
from opord.models import (
    CompanyOPORD,
    OPORDSection,
    Paragraph,
    Tier,
)
from opord.pipeline import AgentNotReadyError, Pipeline


def _confirmed(heading="Enemy Forces", para=Paragraph.SITUATION):
    return OPORDSection(
        paragraph=para,
        heading=heading,
        body="2x BMP-2 observed vicinity PU 9369.",
        tier=Tier.CONFIRMED,
        citations=["BN OPORD para 1a"],
    )


# --- provenance is structural ------------------------------------------------


def test_confirmed_section_requires_a_citation():
    """A confirmed fact with no source is the exact merge this project
    exists to prevent."""
    with pytest.raises(ValueError):
        OPORDSection(
            paragraph=Paragraph.SITUATION,
            heading="Enemy Forces",
            body="2x BMP-2.",
            tier=Tier.CONFIRMED,
            citations=[],
        )


def test_typical_section_does_not_require_a_citation():
    s = OPORDSection(
        paragraph=Paragraph.SITUATION,
        heading="Enemy Forces",
        body="An engineer squad typically brings breaching equipment.",
        tier=Tier.TYPICAL,
    )
    assert s.tier is Tier.TYPICAL


def test_commander_input_section_refuses_a_generated_body():
    """The company scheme of maneuver is the student's judgment and the
    thing being certified. The tool must not write it."""
    with pytest.raises(ValueError):
        OPORDSection(
            paragraph=Paragraph.EXECUTION,
            heading="Scheme of Movement and Maneuver",
            body="1st PLT seizes OBJ BEARS.",
            tier=Tier.COMMANDER_INPUT,
        )


def test_commander_input_section_carries_prompts_instead():
    s = OPORDSection(
        paragraph=Paragraph.EXECUTION,
        heading="Scheme of Movement and Maneuver",
        tier=Tier.COMMANDER_INPUT,
        prompts=["Main effort and why", "Decisive point", "Actions on the objective"],
    )
    assert s.body == ""
    assert "Decisive point" in s.prompts


# --- pipeline locking (ADR-002) ---------------------------------------------


def test_agent_cannot_run_before_its_dependency_is_locked():
    p = Pipeline()
    with pytest.raises(AgentNotReadyError):
        p.run("threat_assessment", lambda: [_confirmed()])


def test_running_in_order_locks_each_agent():
    p = Pipeline()
    p.run("task_organization", lambda: [_confirmed()])
    p.run("general_situation", lambda: [_confirmed()])

    assert p.is_locked("task_organization")
    assert p.is_locked("general_situation")


def test_regenerating_an_agent_clears_everything_downstream():
    p = Pipeline()
    for name in ("task_organization", "general_situation", "threat_assessment"):
        p.run(name, lambda: [_confirmed()])

    cleared = p.regenerate("general_situation", lambda: [_confirmed()])

    assert "threat_assessment" in cleared
    assert not p.is_locked("threat_assessment")
    assert p.is_locked("general_situation")


def test_clearing_is_reported_rather_than_silent():
    p = Pipeline()
    for name in ("task_organization", "general_situation", "threat_assessment", "blue_plan"):
        p.run(name, lambda: [_confirmed()])

    cleared = p.regenerate("task_organization", lambda: [_confirmed()])

    assert set(cleared) >= {"general_situation", "threat_assessment", "blue_plan"}


# --- assembly ----------------------------------------------------------------


def test_assembly_orders_paragraphs_regardless_of_production_order():
    order = CompanyOPORD(company_name="A/4-23")
    order.add(OPORDSection(paragraph=Paragraph.COMMAND_AND_SIGNAL, heading="Signal",
                           body="ASIP primary.", tier=Tier.CONFIRMED, citations=["BN para 5"]))
    order.add(_confirmed())

    md = assemble_markdown(order)

    assert md.index("1. Situation") < md.index("5. Command and Signal")


def test_assembly_shows_the_tier_of_each_section():
    order = CompanyOPORD(company_name="A/4-23")
    order.add(OPORDSection(paragraph=Paragraph.SITUATION, heading="Weather",
                           body="BMNT 0543.", tier=Tier.TYPICAL))
    md = assemble_markdown(order)

    assert "typical" in md.lower()


def test_empty_paragraph_renders_an_explicit_gap():
    """Silence would read as 'nothing to say here'. A gap is a finding."""
    order = CompanyOPORD(company_name="A/4-23")
    order.add(_confirmed())

    md = assemble_markdown(order)

    assert "4. Sustainment" in md
    assert "not generated" in md.lower() or "no content" in md.lower()


def test_commander_input_renders_its_prompts_for_the_student():
    order = CompanyOPORD(company_name="A/4-23")
    order.add(OPORDSection(paragraph=Paragraph.EXECUTION, heading="Scheme of Movement and Maneuver",
                           tier=Tier.COMMANDER_INPUT,
                           prompts=["Main effort and why", "Decisive point"]))
    md = assemble_markdown(order)

    assert "Decisive point" in md
    assert "commander" in md.lower()
