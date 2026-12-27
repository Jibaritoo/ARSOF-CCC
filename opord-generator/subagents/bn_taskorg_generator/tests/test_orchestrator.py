"""Slice 7 test targets: the orchestrator assembles, it does not generate."""

import pytest

from opord.models import Tier
from opord.orchestrator import generate_company_opord
from opord.pipeline import AgentNotReadyError

PAGES = {
    6: """1.(U) Situation.
b. (U) Area of Operations. The AO includes downtown Fayetteville.
Obstacles: The enemy will employ concrete walls.
""",
    11: """2. (U) Mission. TF 4-23 IN (S) attacks to seize key infrastructures.
3. (U) Execution.
(U) Commander's Intent.
(U) Expanded Purpose: To restore the Provisional Government.
""",
    13: """j. (U) Tasks to Subordinate Units.
(U) A/4-23 IN (S) (ME)
7- Seize OBJ BEARS
""",
    17: """4. (U) Sustainment.
(U)Refer to Annex F.
5. (U) Command and Signal.
a. (U) Command.
(U) Command Group at ATK JETS.
""",
}


def test_it_runs_every_built_agent_and_locks_them():
    result = generate_company_opord(PAGES, "A/4-23")

    for agent in ("task_organization", "general_situation", "threat_assessment",
                  "blue_plan", "warning_order", "rubric_compliance"):
        assert result.pipeline.is_locked(agent), agent


def test_it_produces_the_order_the_warno_and_the_rubric():
    result = generate_company_opord(PAGES, "A/4-23")

    assert "OPERATION ORDER" in result.markdown
    assert "WARNING ORDER" in result.warno_markdown
    assert "Rubric Compliance" in result.rubric_markdown


def test_the_rubric_does_not_gate_assembly():
    """A draft with gaps is still a draft the student needs in hand."""
    result = generate_company_opord(PAGES, "A/4-23")

    assert result.rubric.missing, "this fixture is deliberately incomplete"
    assert result.markdown.strip(), "the order was assembled anyway"


def test_extracted_content_carries_citations():
    result = generate_company_opord(PAGES, "A/4-23")

    assert result.cited_count > 0
    for s in result.sections:
        if s.tier is Tier.CONFIRMED:
            assert s.citations


def test_the_companys_own_sections_are_drafted_as_proposals():
    """Per the SME, the tool drafts rather than handing over a blank
    checklist -- but as RECOMMENDED, a proposal to accept, modify or
    reject, never as confirmed fact."""
    result = generate_company_opord(PAGES, "A/4-23")

    som = next(s for s in result.sections if "Scheme of Movement" in s.heading)
    assert som.tier is Tier.RECOMMENDED
    assert som.body.strip()
    assert som.prompts, "a draft still has to be reviewed"
    assert any("proposal" in w.lower() for w in som.warnings)


def test_task_organization_absent_is_stated_not_hidden():
    result = generate_company_opord(PAGES, "A/4-23", task_org=None)

    s = next(s for s in result.sections if s.heading == "Task Organization")
    assert any("has not been run" in w for w in s.warnings)


def test_warno_is_distilled_after_the_plan_is_locked():
    """ADR-003: the WARNO derives from locked output, so it must run last."""
    result = generate_company_opord(PAGES, "A/4-23")

    warno = result.pipeline.output("warning_order")
    assert warno
    assert all(s.heading.startswith("WARNO - ") for s in warno)


def test_running_an_agent_out_of_order_still_refuses():
    from opord.pipeline import Pipeline

    p = Pipeline()
    with pytest.raises(AgentNotReadyError):
        p.run("blue_plan", lambda: [])
