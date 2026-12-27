"""Slice 9 -- one order and one company in, every draft product out."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from taskorg.generation.pptx_generator import generate_pptx
from taskorg.generation.text_generator import render_task_org_markdown
from taskorg.ingestion.execution_matrix import load_enemy_phases
from taskorg.ingestion.loader import load_order_pages

from .agents.friendly_plan import build_friendly_plan
from .agents.proposals import control_measure_grids
from .agents.threat_sketch import build_threat_plan
from .graphics import overlays
from .graphics.coa_sketch import render_coa_sketch
from .graphics.friendly_sketch import render_friendly_sketch
from .orchestrator import GeneratedOPORD, generate_company_opord
from .word import write_docx

# Keyed by the grade sheet's name for each required graphic.
GRAPHIC_FILES = {
    "WARNO": "warno.pptx",
    "GTAO": "gtao.pptx",
    "ENY COA SKETCH": "threat_coa_sketch.pptx",
    "ENY SITTEMP": "enemy_sittemp.pptx",
    "FF COA SKETCH": "friendly_coa_sketch.pptx",
    "FF SOM": "friendly_scheme_of_maneuver.pptx",
    "SOSRA": "sosra.pptx",
}
TASK_ORG_FILES = ("company_taskorg.md", "company_taskorg.pptx")


@dataclass
class Package:
    result: GeneratedOPORD
    written: List[str] = field(default_factory=list)
    skipped: Dict[str, str] = field(default_factory=dict)
    checks: List[str] = field(default_factory=list)


def build_package(order_path: Path, company: str, outdir: Path, task_org=None) -> Package:
    order_path, outdir = Path(order_path), Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    pages = load_order_pages(str(order_path))
    text = "\n".join(pages[n] for n in sorted(pages))
    result = generate_company_opord(pages, company, task_org)
    package = Package(result)

    for name, body in (("company_opord.md", result.markdown),
                       ("company_warno.md", result.warno_markdown),
                       ("rubric_check.md", result.rubric_markdown)):
        (outdir / name).write_text(body, encoding="utf-8")
        package.written.append(name)
    write_docx(result.order, str(outdir / "company_opord.docx"))
    package.written.append("company_opord.docx")
    if task_org:
        (outdir / TASK_ORG_FILES[0]).write_text(render_task_org_markdown(task_org), encoding="utf-8")
        generate_pptx(task_org, str(outdir / TASK_ORG_FILES[1]))
        package.written.extend(TASK_ORG_FILES)

    grids = control_measure_grids(text)
    base = overlays.find_map(order_path, grids) or overlays.plot_grids(grids)
    threat = build_threat_plan(pages, load_enemy_phases(str(order_path)))
    threat_problem = ("; ".join(threat.check()) if threat
                      else "The order has no enemy course of action this tool can read.")
    friendly = build_friendly_plan(pages, company)
    friendly_problem = "" if friendly else (
        f"The order gives {company} no tactical task on a named objective that this tool can read.")

    jobs = [
        ("WARNO", "", lambda p: overlays.render_warno(result.order.warno, company, p)),
        ("GTAO", "", lambda p: overlays.render_gtao(text, base, p)),
        ("ENY COA SKETCH", threat_problem, lambda p: render_coa_sketch(threat, p)),
        ("ENY SITTEMP", threat_problem, lambda p: overlays.render_sittemp(threat, text, base, p)),
        ("FF COA SKETCH", friendly_problem, lambda p: render_friendly_sketch(friendly, p)),
        ("FF SOM", friendly_problem, lambda p: overlays.render_som(friendly, base, p)),
        ("SOSRA", friendly_problem, lambda p: overlays.render_sosra(friendly, p)),
    ]
    for graphic, problem, draw in jobs:
        name = GRAPHIC_FILES[graphic]
        if problem:
            package.skipped[graphic] = problem
            continue
        draw(str(outdir / name))
        package.written.append(name)

    for plan in (threat, friendly):
        if plan:
            package.checks.extend(plan.notes)
    notes = ["DRAFTS. Every graphic still has to be corrected before it counts.", ""]
    notes += [f"Not made - {g}: {why}" for g, why in package.skipped.items()]
    notes += [f"Check: {n}" for n in package.checks]
    (outdir / "READ_FIRST.txt").write_text("\n".join(notes) + "\n", encoding="utf-8")
    package.written.append("READ_FIRST.txt")
    return package
