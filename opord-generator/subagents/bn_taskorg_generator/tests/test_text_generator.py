"""Slice 1I test targets: validate doctrinal correctness, proper
referencing, and completeness of company task organization."""

from taskorg.generation.text_generator import generate_company_task_org, render_task_org_markdown


def test_generated_task_org_includes_all_categories(complete_order):
    task_org = generate_company_task_org(complete_order, company_name="A/1-23 IN")

    assert task_org.organic
    assert task_org.attached
    assert task_org.detached
    assert task_org.direct_support
    assert task_org.general_support


def test_generated_task_org_references_bn_order(complete_order):
    task_org = generate_company_task_org(complete_order, company_name="A/1-23 IN")

    assert task_org.references, "Company task org must reference back to the BN order"


def test_markdown_render_includes_company_name(complete_order):
    task_org = generate_company_task_org(complete_order, company_name="A/1-23 IN")
    md = render_task_org_markdown(task_org)

    assert "A/1-23 IN" in md
    assert "## Organic" in md
    assert "## Attached" in md
    assert "## General Support" in md


def test_markdown_render_includes_command_relationship_label(complete_order):
    """Slice 1B: an attached unit's command relationship (OPCON/TACON/
    ADCON) must appear in the rendered text, not just the unit name."""
    task_org = generate_company_task_org(complete_order, company_name="A/1-23 IN")
    md = render_task_org_markdown(task_org)

    assert "1st PLT, D/1-23 AR" in md
    assert "OPCON" in md


def test_markdown_render_includes_subordinate_structure_and_capabilities(multi_company_order):
    """Slices 1G/1H: personalized task org text shows platoons, squads,
    and their major capabilities."""
    from taskorg.generation.personalize import generate_company_task_org_for

    task_org = generate_company_task_org_for(multi_company_order, "A/1-23 IN")
    md = render_task_org_markdown(task_org)

    assert "## Subordinate Structure (Doctrine)" in md
    assert "1st Rifle Platoon" in md
    assert "Weapons Squad" in md
    assert "M240" in md


def test_markdown_separates_confirmed_from_typical_capabilities(multi_company_order):
    """Slice 1H: confirmed and typical/unconfirmed capabilities must
    render as visibly distinct, never combined into one undifferentiated
    line."""
    from taskorg.generation.personalize import generate_company_task_org_for

    task_org = generate_company_task_org_for(multi_company_order, "B/1-23 IN")
    md = render_task_org_markdown(task_org)

    assert "Engineer Squad, 12th EN" in md
    assert "[typical, unconfirmed:" in md

    # Find the engineer squad's line and confirm the typical marker is
    # in a separate bracketed clause, not blended into the confirmed
    # parenthetical.
    engineer_line = next(line for line in md.splitlines() if "Engineer Squad, 12th EN" in line)
    assert "[typical, unconfirmed:" in engineer_line
    assert "breach" in engineer_line.lower() or "demolition" in engineer_line.lower()
