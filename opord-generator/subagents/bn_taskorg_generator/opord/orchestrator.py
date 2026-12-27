"""Slice 7 -- Final Orchestrator. Runs the pipeline, assembles, checks.

Assembly only, never generation (agent-design.md #7). It sequences
agents in dependency order, hands each the inputs it needs, and
produces the document plus the WARNO plus the rubric report. It does
not re-derive or improve content it has no domain context on.

The rubric check runs but deliberately does NOT gate assembly. It
reports to the student before they brief; a draft with gaps is still a
draft they need in their hands.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from taskorg.models import CompanyTaskOrg

from .agents import (
    blue_plan,
    general_situation,
    task_organization,
    threat_assessment,
    warning_order,
)
from .assembly import assemble_markdown
from .models import CompanyOPORD, OPORDSection, Tier
from .pipeline import Pipeline
from .rubric import RubricReport, check, render_report


@dataclass
class GeneratedOPORD:
    order: CompanyOPORD
    markdown: str
    warno_markdown: str
    rubric: RubricReport
    rubric_markdown: str
    pipeline: Pipeline
    sections: List[OPORDSection] = field(default_factory=list)

    @property
    def cited_count(self) -> int:
        return sum(1 for s in self.sections if s.tier is Tier.CONFIRMED)

    @property
    def commander_input_count(self) -> int:
        return sum(1 for s in self.sections if s.tier is Tier.COMMANDER_INPUT)


def generate_company_opord(
    pages: Dict[int, str],
    company_name: str,
    task_org: Optional[CompanyTaskOrg] = None,
) -> GeneratedOPORD:
    """Run every built agent in dependency order and assemble the result."""
    pipeline = Pipeline()

    pipeline.run("task_organization", lambda: task_organization.generate(task_org))

    unit_names = (
        [u.name for u in (task_org.attached + task_org.direct_support + task_org.general_support)]
        if task_org else None
    )
    pipeline.run(
        "general_situation",
        lambda: general_situation.generate(pages, task_org_units=unit_names),
    )
    pipeline.run("threat_assessment", lambda: threat_assessment.generate(pages))
    pipeline.run("blue_plan", lambda: blue_plan.generate(pages, company_name))

    locked = pipeline.all_sections()
    warno = pipeline.run("warning_order", lambda: warning_order.generate(locked))

    order = CompanyOPORD(company_name=company_name)
    for s in locked:
        order.add(s)
    order.warno = list(warno)

    report = check(order)
    pipeline.run("rubric_compliance", lambda: [])

    return GeneratedOPORD(
        order=order,
        markdown=assemble_markdown(order),
        warno_markdown=warning_order.render_markdown(warno, company_name),
        rubric=report,
        rubric_markdown=render_report(report),
        pipeline=pipeline,
        sections=locked,
    )
