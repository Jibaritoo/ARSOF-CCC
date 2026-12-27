"""Slice 1I -- Generate Company Task Organization (Text).

Acceptance criteria: company order outlines organic, attached,
detached, direct support, and general support assets; each element
is referenced back to the BN order. Slice 1G/1H: also shows the
requesting company's doctrinal subordinate structure and major
capabilities.
"""

from typing import List

from ..doctrine.command_relationships import describe_command_relationship
from ..models import BNOrder, CompanyTaskOrg, Unit


def generate_company_task_org(order: BNOrder, company_name: str) -> CompanyTaskOrg:
    """Build a company-level task organization from a validated BN order.

    Note: this is the full battalion-wide dump (Slice 1I), with no
    doctrinal subordinate structure attached. For a task org scoped to
    a single requesting company (including its subordinate structure),
    see generation/personalize.py (Slices 1G/1K).
    """
    references: List[str] = []
    if order.task_org_line_present:
        references.append("BN Task Organization line")
    if order.control_measures:
        references.append("BN graphics / control measures")

    return CompanyTaskOrg(
        company_name=company_name,
        organic=order.organic_units,
        attached=order.attached_units,
        detached=order.detached_units,
        direct_support=order.direct_support_assets,
        general_support=order.general_support_assets,
        references=references,
    )


def _format_tags(u: Unit) -> str:
    """Confirmed info only (command relationship, stated capabilities,
    notes, habitual tag) -- goes in round parens. Typical/unconfirmed
    capabilities are handled separately in _format_typical() and must
    never be merged into this."""
    tags = []
    if u.command_relationship:
        tags.append(u.command_relationship)
    if u.is_habitual:
        tags.append("habitual")
    if u.capabilities:
        tags.append(", ".join(u.capabilities))
    if u.notes:
        tags.append(u.notes)
    return f" ({'; '.join(tags)})" if tags else ""


def _format_typical(u: Unit) -> str:
    """Slice 1H: 'common knowledge' typical capabilities, visibly
    labeled as unconfirmed and kept in square brackets so it can never
    be mistaken for a confirmed fact from _format_tags()."""
    if not u.typical_capabilities:
        return ""
    return f" [typical, unconfirmed: {', '.join(u.typical_capabilities)}]"


def _format_unit_lines(u: Unit) -> List[str]:
    """Slice 1B: the command relationship's *consequence* goes on its
    own indented line rather than inside the parenthesised tag list.

    It has to be separate: the responsibility text contains its own
    semicolons, and the tag list is semicolon-separated, so inlining it
    swallows every tag that follows (a stated capability like "Mounted"
    became unreadable). Separating it also puts the thing a commander
    acts on -- what they are now responsible for -- on its own line
    instead of buried mid-parenthetical.
    """
    lines = [_format_unit_line(u)]
    responsibility = describe_command_relationship(u.command_relationship)
    if responsibility:
        lines.append(f"  - {u.command_relationship}: {responsibility}")
    return lines


def _format_unit_line(u: Unit) -> str:
    """Render a unit with its command relationship (Slice 1B),
    confirmed capabilities (Slice 1H), any notes, and typical/
    unconfirmed capabilities (Slice 1H) kept visibly separate, e.g.
    '1st Platoon, D/1-23 AR (OPCON; MICLIC)' or
    'Engineer Squad, 12th EN (TACON) [typical, unconfirmed: Breaching/demolition equipment]'."""
    return f"- {u.name}{_format_tags(u)}{_format_typical(u)}"


def _render_subordinate_structure(subordinate_structure: List[Unit]) -> List[str]:
    """Slice 1G: render the doctrinal platoon/squad breakdown with
    indentation showing the two echelons."""
    lines: List[str] = []
    for level1 in subordinate_structure:
        lines.append(f"- {level1.name}{_format_tags(level1)}{_format_typical(level1)}")
        for level2 in level1.subordinates:
            lines.append(f"  - {level2.name}{_format_tags(level2)}{_format_typical(level2)}")
    return lines


def render_task_org_markdown(task_org: CompanyTaskOrg) -> str:
    """Render a CompanyTaskOrg as readable markdown."""
    lines = [f"# Task Organization — {task_org.company_name}", ""]

    def _section(title: str, units: List[Unit]) -> None:
        lines.append(f"## {title}")
        if units:
            for u in units:
                lines.extend(_format_unit_lines(u))
        else:
            lines.append("- None")
        lines.append("")

    if task_org.subordinate_structure:
        lines.append("## Subordinate Structure (Doctrine)")
        if task_org.company_type:
            lines.append(f"*Template: {task_org.company_type}*")
        lines.extend(_render_subordinate_structure(task_org.subordinate_structure))
        lines.append("")

    _section("Organic", task_org.organic)
    _section("Attached", task_org.attached)
    _section("Detached", task_org.detached)
    _section("Direct Support", task_org.direct_support)
    _section("General Support", task_org.general_support)

    if task_org.references:
        lines.append("## References")
        for r in task_org.references:
            lines.append(f"- {r}")
        lines.append("")

    if task_org.warnings:
        lines.append("## ⚠ Warnings")
        for w in task_org.warnings:
            lines.append(f"- {w}")

    return "\n".join(lines)
