"""Slice 1J test targets: validate alignment between text and graphic."""

import pytest
from pptx import Presentation

from taskorg.generation.pptx_generator import generate_pptx
from taskorg.generation.text_generator import generate_company_task_org


def test_pptx_title_matches_company_name(complete_order, tmp_path):
    task_org = generate_company_task_org(complete_order, company_name="A/1-23 IN")
    out_path = tmp_path / "taskorg.pptx"

    generate_pptx(task_org, str(out_path))

    prs = Presentation(str(out_path))
    slide = prs.slides[0]
    assert "A/1-23 IN" in slide.shapes.title.text


def test_pptx_table_row_count_matches_unit_count(complete_order, tmp_path):
    """Every unit in the task org should get exactly one table row,
    plus the header row -- this is the current, minimal stand-in for
    'text and graphic align' until a doctrinal layout is specced."""
    task_org = generate_company_task_org(complete_order, company_name="A/1-23 IN")
    out_path = tmp_path / "taskorg.pptx"

    generate_pptx(task_org, str(out_path))

    total_units = (
        len(task_org.organic)
        + len(task_org.attached)
        + len(task_org.detached)
        + len(task_org.direct_support)
        + len(task_org.general_support)
    )

    prs = Presentation(str(out_path))
    table = prs.slides[0].shapes[1].table
    assert len(table.rows) == total_units + 1  # +1 header row


def test_pptx_every_unit_name_appears_in_table(complete_order, tmp_path):
    task_org = generate_company_task_org(complete_order, company_name="A/1-23 IN")
    out_path = tmp_path / "taskorg.pptx"

    generate_pptx(task_org, str(out_path))

    prs = Presentation(str(out_path))
    table = prs.slides[0].shapes[1].table
    cell_text = {table.cell(r, 1).text for r in range(1, len(table.rows))}

    all_units = (
        task_org.organic + task_org.attached + task_org.detached
        + task_org.direct_support + task_org.general_support
    )
    for unit in all_units:
        assert unit.name in cell_text


def test_pptx_includes_subordinate_structure_and_capabilities(multi_company_order, tmp_path):
    """Slices 1G/1H: personalized (not full-BN-dump) task orgs include
    the doctrinal subordinate structure and capability columns."""
    from taskorg.generation.personalize import generate_company_task_org_for

    task_org = generate_company_task_org_for(multi_company_order, "A/1-23 IN")
    out_path = tmp_path / "taskorg.pptx"

    generate_pptx(task_org, str(out_path))

    prs = Presentation(str(out_path))
    table = prs.slides[0].shapes[1].table

    assert table.cell(0, 2).text == "Capabilities (Confirmed)"
    assert table.cell(0, 3).text == "Typical Capabilities (Unconfirmed)"

    unit_names = {table.cell(r, 1).text for r in range(1, len(table.rows))}
    assert "1st Rifle Platoon" in unit_names
    assert "Weapons Squad" in unit_names

    capability_cells = {table.cell(r, 2).text for r in range(1, len(table.rows))}
    assert any("M240" in c for c in capability_cells)


def test_pptx_confirmed_and_typical_capabilities_are_separate_columns(multi_company_order, tmp_path):
    """Slice 1H: an attached Engineer Squad with no explicit capability
    note in the order should show nothing in the confirmed column but
    something in the typical column -- and they must never collide in
    the same cell."""
    from taskorg.generation.personalize import generate_company_task_org_for

    task_org = generate_company_task_org_for(multi_company_order, "B/1-23 IN")
    out_path = tmp_path / "taskorg.pptx"

    generate_pptx(task_org, str(out_path))

    prs = Presentation(str(out_path))
    table = prs.slides[0].shapes[1].table

    engineer_row = next(
        r for r in range(1, len(table.rows))
        if table.cell(r, 1).text == "Engineer Squad, 12th EN"
    )
    assert table.cell(engineer_row, 2).text == ""  # no confirmed capability in fixture
    assert "Breaching" in table.cell(engineer_row, 3).text or "breach" in table.cell(engineer_row, 3).text.lower()
