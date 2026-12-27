"""Slice 1 as a pipeline agent -- adapts the Task Organization module.

Task Organization was built first and standalone, producing a
CompanyTaskOrg. The other six agents produce OPORDSection objects. This
adapter translates one into the other so Slice 1 plugs into the same
spine as everything else, without changing the module that already
works and has its own fifteen slices of tests behind it.

It closes grade sheet block 2 (Introduction, Task Org), whose sub-items
are attachments, detachments, direct and general support assets, and
personnel/weapons/vehicles/equipment counts.

The attribution warnings Slice 1K produces are carried through rather
than dropped. A support asset the battalion attributed to itself rather
than to a company is exactly the kind of thing that should survive into
the company order as a flag -- that silent drop was a real bug once.
"""

from __future__ import annotations

from typing import List, Optional

from taskorg.models import CompanyTaskOrg, Unit

from ..models import OPORDSection, Paragraph, Tier


def _render_units(units: List[Unit]) -> str:
    lines = []
    for u in units:
        bits = []
        if u.command_relationship:
            bits.append(u.command_relationship)
        if u.is_habitual:
            bits.append("habitual")
        if u.effective_time:
            bits.append(u.effective_time)
        suffix = f" ({'; '.join(bits)})" if bits else ""
        lines.append(f"- {u.name}{suffix}")
        if u.capabilities:
            lines.append(f"    confirmed: {', '.join(u.capabilities)}")
        if u.typical_capabilities:
            lines.append(f"    typical (unconfirmed): {', '.join(u.typical_capabilities)}")
    return "\n".join(lines)


def generate(task_org: Optional[CompanyTaskOrg]) -> List[OPORDSection]:
    """Translate a CompanyTaskOrg into Paragraph 1 sections."""
    if task_org is None:
        return [OPORDSection(
            paragraph=Paragraph.SITUATION,
            heading="Task Organization",
            tier=Tier.COMMANDER_INPUT,
            prompts=["Attachments", "Detachments", "Direct and general support assets",
                     "Personnel, weapons, vehicles and equipment counts"],
            warnings=["Task Organization has not been run. It is the first agent in the "
                      "pipeline and everything downstream depends on it."],
        )]

    sections: List[OPORDSection] = []
    citation = (task_org.references or ["BN OPORD, Task Organization"])[0]

    groups = (
        ("Task Organization - Attachments", task_org.attached),
        ("Task Organization - Detachments", task_org.detached),
        ("Task Organization - Direct Support", task_org.direct_support),
        ("Task Organization - General Support", task_org.general_support),
    )
    for heading, units in groups:
        if units:
            sections.append(OPORDSection(
                paragraph=Paragraph.SITUATION, heading=heading,
                body=_render_units(units), tier=Tier.CONFIRMED, citations=[citation],
            ))

    if task_org.subordinate_structure:
        body = _render_units(task_org.subordinate_structure)
        sections.append(OPORDSection(
            paragraph=Paragraph.SITUATION,
            heading="Task Organization - Organic Structure (doctrine)",
            body=body, tier=Tier.CONFIRMED,
            citations=[f"Doctrine template: {task_org.company_type}"],
            prompts=["Confirm personnel, weapons, vehicle and equipment counts against the MTOE"],
        ))

    if not sections:
        sections.append(OPORDSection(
            paragraph=Paragraph.SITUATION, heading="Task Organization",
            tier=Tier.COMMANDER_INPUT,
            prompts=["Attachments", "Detachments", "Direct and general support assets"],
            warnings=["Task Organization produced no attached, detached or support elements "
                      "for this company."],
        ))

    # Slice 1K's attribution warnings must not be lost in translation.
    if task_org.warnings:
        sections.append(OPORDSection(
            paragraph=Paragraph.SITUATION,
            heading="Task Organization - Attribution Warnings",
            tier=Tier.RECOMMENDED,
            body="\n".join(f"- {w}" for w in task_org.warnings),
            warnings=["Raised while scoping the battalion task organization to this company. "
                      "Verify each before briefing."],
        ))

    return sections
