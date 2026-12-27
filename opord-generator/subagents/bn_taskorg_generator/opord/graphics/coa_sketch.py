"""Slice 8 -- draw a CoaPlan on one letter page, as editable shapes.

No decisions are made here: what is drawn, where, and why all come from
the plan. Shapes are native PowerPoint, so a student corrects the draft
by moving things rather than redrawing it.
"""

from __future__ import annotations

import math
from typing import List, Sequence, Tuple

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

from .coa_plan import THREAT_STUDENT_ITEMS, CoaPlan, SketchUnit

RED = RGBColor(0xC0, 0x00, 0x00)
BLACK = RGBColor(0, 0, 0)
GREY = RGBColor(0x59, 0x59, 0x59)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

_W, _H = 11.0, 8.5
_MAIN = (0.3, 1.0, 7.5, 7.05)          # left, top, right, bottom
_SIDE_X = (7.65, 10.7)
_DOTS = {"team": 0, "squad": 1, "section": 2, "platoon": 3}
_BARS = {"company": "I", "battalion": "II", "brigade": "X"}


class UndrawablePlanError(ValueError):
    """Raised when a plan breaks the rules for a sketch."""


def _flat(shape):
    """Drop the theme's shadow, which PowerPoint adds through the style."""
    style = shape._element.find(qn("p:style"))
    if style is not None:
        style.find(qn("a:effectRef")).set("idx", "0")


class _Pen:
    def __init__(self, slide):
        self.shapes = slide.shapes

    def text(self, x, y, w, h, text, size=10, bold=False, color=BLACK, align=PP_ALIGN.LEFT,
             anchor=MSO_ANCHOR.TOP):
        box = self.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = box.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = anchor
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        lines = text if isinstance(text, list) else [(text, size, bold)]
        for i, (t, s, b) in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = align
            r = p.add_run()
            r.text, r.font.size, r.font.bold = t, Pt(s), b
            r.font.name, r.font.color.rgb = "Arial", color
        return box

    def shape(self, kind, x, y, w, h, line=BLACK, width=1.5, fill=None):
        s = self.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
        if fill is None:
            s.fill.background()
        else:
            s.fill.solid()
            s.fill.fore_color.rgb = fill
        s.line.color.rgb, s.line.width = line, Pt(width)
        _flat(s)
        return s

    def line(self, x1, y1, x2, y2, color=BLACK, width=1.5, dashed=False, arrow=False):
        c = self.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1),
                                      Inches(x2), Inches(y2))
        c.line.color.rgb, c.line.width = color, Pt(width)
        if dashed:
            c.line.dash_style = MSO_LINE.DASH
        if arrow:
            ln = c.line._get_or_add_ln()
            ln.append(ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "lg", "len": "lg"}))
        _flat(c)
        return c

    def path(self, points: Sequence[Tuple[float, float]], color, width):
        fb = self.shapes.build_freeform(int(points[0][0] * 914400), int(points[0][1] * 914400))
        fb.add_line_segments([(int(x * 914400), int(y * 914400)) for x, y in points[1:]],
                             close=False)
        s = fb.convert_to_shape()
        s.fill.background()
        s.line.color.rgb, s.line.width = color, Pt(width)
        _flat(s)


def _unit(pen: _Pen, cx, cy, size, echelon, reinforced=False):
    """A hostile infantry unit: diamond frame, crossed lines, echelon above."""
    h = size / 2
    pen.shape(MSO_SHAPE.DIAMOND, cx - h, cy - h, size, size, RED, 1.75, WHITE)
    q = size / 4
    pen.line(cx - q, cy - q, cx + q, cy + q, RED, 1.5)
    pen.line(cx - q, cy + q, cx + q, cy - q, RED, 1.5)
    top = cy - h - size * 0.17
    if echelon in _DOTS:
        n, d, gap = _DOTS[echelon], size * 0.11, size * 0.19
        for i in range(n):
            x = cx + (i - (n - 1) / 2) * gap
            pen.shape(MSO_SHAPE.OVAL, x - d / 2, top, d, d, BLACK, 0.5, BLACK)
    else:
        pen.text(cx - h, top - size * 0.12, size, size * 0.25, _BARS[echelon], size * 18, True,
                 align=PP_ALIGN.CENTER)
    if reinforced:
        pen.text(cx + size * 0.3, top - size * 0.06, size * 0.5, size * 0.25, "(+)",
                 max(8, size * 16), True)


def _ticks(pen: _Pen, cx, cy, rx, ry, count, length, start=0.0, sweep=360.0, color=RED, width=1.25):
    for i in range(count):
        a = math.radians(start + sweep * (i + 0.5) / count)
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        nx, ny = math.cos(a) / rx, math.sin(a) / ry
        n = math.hypot(nx, ny)
        pen.line(x, y, x + nx / n * length, y + ny / n * length, color, width)


def _strong_point(pen: _Pen, cx, cy, rx, ry):
    pen.shape(MSO_SHAPE.OVAL, cx - rx, cy - ry, 2 * rx, 2 * ry, RED, 1.75)
    _ticks(pen, cx, cy, rx, ry, 16, 0.07)


def _retain(pen: _Pen, cx, cy, rx, ry):
    """Retain: an open ring with an arrowhead, outward ticks, and an R."""
    start, sweep = 290.0, 325.0
    pts = [(cx + rx * math.cos(math.radians(start + sweep * i / 90)),
            cy + ry * math.sin(math.radians(start + sweep * i / 90))) for i in range(91)]
    pen.path(pts, BLACK, 1.75)
    (x1, y1), (x2, y2) = pts[-4], pts[-1]
    pen.line(x1, y1, x2, y2, BLACK, 1.75, arrow=True)
    _ticks(pen, cx, cy, rx, ry, 22, 0.08, start + 8, sweep - 24, BLACK, 1.0)
    pen.shape(MSO_SHAPE.RECTANGLE, cx + rx - 0.13, cy - 0.13, 0.26, 0.26, WHITE, 0.5, WHITE)
    pen.text(cx + rx - 0.13, cy - 0.13, 0.26, 0.26, "R", 14, True,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def _cap(text: str) -> str:
    return text[:1].upper() + text[1:]


def _label(u: SketchUnit) -> List[Tuple[str, int, bool]]:
    return [(f"{u.role}: {u.task.upper()} {' and '.join(u.sites)}", 10, True),
            (f"IOT {u.purpose[:1].lower() + u.purpose[1:]}", 9, False)]


def _action(phase) -> str:
    covers = phase.friendly_phases
    during = f" (friendly phase{'s' if ' ' in covers else ''} {covers})" if covers else ""
    return phase.action + during


def _main_panel(pen: _Pen, plan: CoaPlan):
    left, top, right, bottom = _MAIN
    pen.shape(MSO_SHAPE.RECTANGLE, left, top, right - left, bottom - top, BLACK, 1.5)
    ph = plan.phases[plan.decisive_phase - 1]
    pen.text(left + 0.1, top + 0.06, 6.5, 0.42,
             [(f"PHASE {ph.number} (DECISIVE): {ph.name.upper()}", 11, True),
              (_action(ph), 9, False)])
    pen.line(right - 0.3, top + 0.6, right - 0.3, top + 0.2, BLACK, 1.75, arrow=True)
    pen.text(right - 0.45, top + 0.6, 0.3, 0.2, "N", 10, True, align=PP_ALIGN.CENTER)

    area_w, area_h = right - left, bottom - top
    for u in plan.units:
        cx, cy = left + u.x * area_w, top + 0.1 + u.y * area_h * 0.93
        main = u.role == "ME"
        rx, ry = (2.0, 0.98) if main else (0.98, 0.72)
        if u.task == "retain":
            _retain(pen, cx, cy, rx, ry)
        if main and len(u.sites) == 2:
            _unit(pen, cx, cy + 0.02, 0.78, u.echelon, u.reinforced)
            for sx, site in ((cx - 1.18, u.sites[0]), (cx + 1.1, u.sites[1])):
                if plan.strong_points:
                    _strong_point(pen, sx, cy, 0.5, 0.32)
                pen.text(sx - 0.46, cy - 0.2, 0.92, 0.4, site, 9, True,
                         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        else:
            if plan.strong_points:
                _strong_point(pen, cx, cy + 0.03, 0.62, 0.5)
            _unit(pen, cx, cy + 0.08, 0.6, u.echelon, u.reinforced)
        if main:
            star = pen.shape(MSO_SHAPE.STAR_5_POINT, cx - 0.17, cy + 0.5, 0.34, 0.34, BLACK, 1, BLACK)
            star.name = "Decisive point"
            pen.text(cx + 0.21, cy + 0.56, 0.4, 0.25, "DP", 12, True)
            pen.text(cx - 2.9, cy - ry - 0.52, 5.8, 0.4, _label(u), align=PP_ALIGN.CENTER)
        else:
            pen.text(cx - 1.12, cy + ry + 0.12, 2.24, 0.7, _label(u), align=PP_ALIGN.CENTER)

    if plan.reserve:
        r, cx = plan.reserve, left + 0.5 * area_w
        cy = top + 0.83 * area_h
        me = next(u for u in plan.units if u.role == "ME")
        pen.line(cx, cy - 0.5, cx, top + 0.1 + me.y * area_h * 0.93 + 1.12, RED, 2.25, True, True)
        _unit(pen, cx, cy, 0.5, r.echelon)
        pen.text(cx + 0.1, cy - 1.0, 0.95, 0.4,
                 [("Reinforce", 9, True), (r.timing, 8, False)])
        pen.text(cx - 1.0, cy + 0.3, 2.0, 0.36,
                 [("RESERVE", 9, True), (f"from {r.location}", 9, False)], align=PP_ALIGN.CENTER)


def _side_panel(pen: _Pen, plan: CoaPlan, phase, top, height):
    left, right = _SIDE_X
    pen.shape(MSO_SHAPE.RECTANGLE, left, top, right - left, height, BLACK, 1)
    pen.text(left + 0.08, top + 0.05, right - left - 0.16, 0.7,
             [(f"PHASE {phase.number}: {phase.name.upper()}", 10, True), (_action(phase), 9, False)])
    for u in plan.units:
        cx = left + 0.35 + u.x * (right - left - 0.7)
        cy = top + 0.82 + u.y * (height - 0.95) * 0.95
        _unit(pen, cx, cy, 0.34, u.echelon, False)
        pen.text(cx + 0.2, cy - 0.08, 0.4, 0.16, u.role, 8, True)


def render_coa_sketch(plan: CoaPlan, out_path: str) -> str:
    """Draw the plan. Refuses one that breaks the rules for a sketch."""
    problems = plan.check()
    if problems:
        raise UndrawablePlanError("This plan cannot be drawn yet:\n- " + "\n- ".join(problems))

    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(_W), Inches(_H)
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    pen = _Pen(slide)

    who = "THREAT" if plan.side == "threat" else "FRIENDLY"
    pen.text(0.3, 0.25, 7.6, 0.35, f"{who} COA SKETCH: {plan.form.upper()}", 18, True)
    pen.text(0.3, 0.64, 7.6, 0.3,
             f"{_cap(plan.parent_echelon)}, drawn one level down. NOT TO SCALE.", 10, color=GREY)
    pen.text(7.65, 0.28, 3.05, 0.6,
             [("DRAFT - correct before briefing", 10, True),
              ("Check symbols against FM 1-02.2", 9, False)], color=RED, align=PP_ALIGN.RIGHT)

    _main_panel(pen, plan)
    others = [p for p in plan.phases if p.number != plan.decisive_phase]
    gap, total = 0.12, _MAIN[3] - _MAIN[1]
    height = (total - gap * (len(others) - 1)) / len(others)
    for i, phase in enumerate(others):
        _side_panel(pen, plan, phase, _MAIN[1] + i * (height + gap), height)

    pen.text(0.3, 7.2, 10.4, 1.1, [
        (f"PURPOSE: {_cap(plan.purpose)}.", 10, True),
        (f"DECISIVE POINT: {_cap(plan.decisive_point)}. Decisive because it {plan.decisive_why}.",
         10, False),
        ("Sources: " + "; ".join(dict.fromkeys(
            s for s in [plan.source, *(p.source for p in plan.phases),
                        plan.reserve.source if plan.reserve else ""] if s)), 8, False),
    ])

    slide.notes_slide.notes_text_frame.text = "\n".join(
        ["CHECK BEFORE BRIEFING", *plan.notes, "",
         "The order does not place these. Add them from your own analysis:",
         *(f"- {i}" for i in THREAT_STUDENT_ITEMS)])
    prs.save(out_path)
    return out_path
