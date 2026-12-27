"""Slice 1J -- Generate Company Task Organization (PowerPoint).

Acceptance criteria: text and graphic align; doctrinally sound.

This is a minimal placeholder slide (title + table) so the pipeline
produces a real .pptx end-to-end. Before building the actual doctrinal
graphic (box-and-line task org chart with unit symbols), read
/mnt/skills/public/pptx/SKILL.md for layout and design conventions.
"""

from pptx import Presentation
from pptx.util import Inches

from ..models import CompanyTaskOrg, Unit


def _flatten_subordinate_rows(subordinate_structure) -> list:
    """Slice 1G: flatten the two-echelon doctrinal structure into
    (label, unit) rows for the table, indenting squads under their platoon."""
    rows = []
    for level1 in subordinate_structure:
        rows.append(("Subordinate", level1))
        for level2 in level1.subordinates:
            rows.append(("  Subordinate", level2))
    return rows


def generate_pptx(task_org: CompanyTaskOrg, output_path: str) -> str:
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[5])  # title-only layout
    slide.shapes.title.text = f"Task Organization — {task_org.company_name}"

    subordinate_rows = _flatten_subordinate_rows(task_org.subordinate_structure)

    groups = (
        ("Organic", task_org.organic),
        ("Attached", task_org.attached),
        ("Detached", task_org.detached),
        ("Direct Support", task_org.direct_support),
        ("General Support", task_org.general_support),
    )

    rows = 1 + len(subordinate_rows) + sum(len(units) for _, units in groups)
    rows = max(rows, 2)

    table_shape = slide.shapes.add_table(rows, 4, Inches(0.5), Inches(1.3), Inches(9), Inches(5.2))
    table = table_shape.table
    table.cell(0, 0).text = "Relationship"
    table.cell(0, 1).text = "Unit"
    table.cell(0, 2).text = "Capabilities (Confirmed)"
    table.cell(0, 3).text = "Typical Capabilities (Unconfirmed)"

    r = 1

    def _write_row(label: str, u: Unit) -> None:
        nonlocal r
        if r >= rows:
            return
        display_label = f"{label} ({u.command_relationship})" if u.command_relationship else label
        table.cell(r, 0).text = display_label
        table.cell(r, 1).text = u.name
        table.cell(r, 2).text = ", ".join(u.capabilities) if u.capabilities else ""
        table.cell(r, 3).text = ", ".join(u.typical_capabilities) if u.typical_capabilities else ""
        r += 1

    for label, unit in subordinate_rows:
        _write_row(label, unit)

    for label, units in groups:
        for u in units:
            _write_row(label, u)

    prs.save(output_path)
    return output_path
