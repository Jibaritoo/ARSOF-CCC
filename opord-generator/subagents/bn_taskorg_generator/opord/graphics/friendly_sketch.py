"""Slice 9 -- draw the friendly COA sketch from a CoaPlan, one letter page."""

from __future__ import annotations

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches

from .coa_plan import CoaPlan
from .coa_sketch import BLACK, GREY, RED, WHITE, UndrawablePlanError, _Pen

BLUE = RGBColor(0x00, 0x4C, 0x99)


def friendly_unit(pen: _Pen, cx, cy, width, role=""):
    """A friendly infantry platoon: rectangle, crossed lines, three dots."""
    w, h = width, width / 1.5
    left, top = cx - w / 2, cy - h / 2
    pen.shape(MSO_SHAPE.RECTANGLE, left, top, w, h, BLUE, 1.75, WHITE)
    pen.line(left, top, left + w, top + h, BLUE, 1.25)
    pen.line(left, top + h, left + w, top, BLUE, 1.25)
    d = width * 0.09
    for i in (-1, 0, 1):
        pen.shape(MSO_SHAPE.OVAL, cx + i * d * 1.7 - d / 2, top - d * 1.6, d, d, BLACK, 0.5, BLACK)
    if role:
        pen.text(left + w + 0.04, cy - 0.08, 0.45, 0.18, role, 9, True)


def render_friendly_sketch(plan: CoaPlan, out_path: str) -> str:
    problems = plan.check()
    if problems:
        raise UndrawablePlanError("This plan cannot be drawn yet:\n- " + "\n- ".join(problems))
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(11), Inches(8.5)
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    pen = _Pen(slide)
    me, se1, se2 = plan.units
    objective = me.sites[0]

    pen.text(0.3, 0.25, 7.6, 0.35, f"FRIENDLY COA SKETCH: {plan.form.upper()}", 18, True)
    pen.text(0.3, 0.64, 7.6, 0.3, "Company, drawn one level down. NOT TO SCALE.", 10, color=GREY)
    pen.text(7.65, 0.28, 3.05, 0.6, [("DRAFT - proposed platoon tasks", 10, True),
                                     ("Check against FM 1-02.2", 9, False)],
             color=RED, align=PP_ALIGN.RIGHT)

    pen.shape(MSO_SHAPE.RECTANGLE, 0.3, 1.0, 7.2, 6.05)
    phase = plan.phases[2]
    pen.text(0.4, 1.06, 7.0, 0.7, [(f"PHASE 3 (DECISIVE): {phase.name.upper()}", 11, True),
                                   (phase.action, 9, False)])
    pen.shape(MSO_SHAPE.OVAL, 2.7, 2.0, 2.4, 1.2, BLACK, 2)
    pen.text(2.7, 2.0, 2.4, 1.2, objective, 14, True, align=PP_ALIGN.CENTER,
             anchor=MSO_ANCHOR.MIDDLE)
    pen.shape(MSO_SHAPE.STAR_5_POINT, 4.75, 1.95, 0.34, 0.34, BLACK, 1, BLACK).name = "Decisive point"
    pen.text(5.14, 2.01, 0.4, 0.25, "DP", 12, True)

    friendly_unit(pen, 3.9, 5.2, 0.9, "ME")
    pen.line(3.9, 4.75, 3.9, 3.25, BLUE, 6, arrow=True)
    pen.text(2.6, 5.7, 2.6, 0.55, [(f"ME: {me.task.upper()} {objective}", 10, True),
                                   (f"IOT {me.purpose}", 9, False)], align=PP_ALIGN.CENTER)
    for unit, cx, aim, label_x in ((se1, 1.35, 2.85, 0.4), (se2, 6.35, 4.95, 5.0)):
        friendly_unit(pen, cx, 4.3, 0.75, unit.role)
        pen.line(cx, 3.95, aim, 3.1, BLUE, 2, arrow=True)
        pen.text(label_x, 4.7, 2.4, 0.7, [(f"{unit.role}: {unit.task.upper()}", 10, True),
                                          (f"IOT {unit.purpose}", 9, False)],
                 align=PP_ALIGN.CENTER)

    others = [p for p in plan.phases if p.number != plan.decisive_phase]
    for i, p in enumerate(others):
        top = 1.0 + i * 2.04
        pen.shape(MSO_SHAPE.RECTANGLE, 7.65, top, 3.05, 1.97, BLACK, 1)
        pen.text(7.73, top + 0.05, 2.9, 0.9,
                 [(f"PHASE {p.number}: {p.name.upper()}", 10, True), (p.action, 9, False)])
        for u, x in zip((se1, me, se2), (8.15, 9.0, 9.85)):
            friendly_unit(pen, x, top + (1.55 if u.role != "ME" else 1.4), 0.4)
            pen.text(x - 0.2, top + 1.72, 0.4, 0.16, u.role, 8, True, align=PP_ALIGN.CENTER)

    pen.text(0.3, 7.2, 10.4, 1.1, [
        (f"PURPOSE: {plan.purpose}.", 10, True),
        (f"DECISIVE POINT: {plan.decisive_point}. Decisive because it {plan.decisive_why}.", 10, False),
        (f"Sources: {plan.source}. Platoon tasks are proposed.", 8, False)])
    slide.notes_slide.notes_text_frame.text = "\n".join(plan.notes)
    prs.save(out_path)
    return out_path
