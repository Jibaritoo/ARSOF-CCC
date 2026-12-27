"""Slice 9 -- WARNO, GTAO, SITTEMP, FF SOM and SOSRA draft slides.

A symbol is placed only at a grid the order states. The background is the
order's own map page when its grid labels can be read; otherwise stated
grids are plotted relative to each other and the slide says so.
"""

from __future__ import annotations

import io
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches

from ..agents.proposals import control_measure_grids
from .coa_plan import CoaPlan
from .coa_sketch import BLACK, GREY, RED, WHITE, _Pen, _unit
from .friendly_sketch import BLUE, friendly_unit
from .georef import fit_page_grid, parse_grid

# The map area on the page: left, top, width, height in inches.
_AREA = (0.3, 1.0, 7.6, 6.9)
_SIDE_X = 8.1

Place = Callable[[str], Optional[Tuple[float, float]]]


@dataclass
class Base:
    note: str
    names: List[str]                        # control measures that can be placed
    place: Place                            # name -> page position in inches
    image: Optional[bytes] = None
    box: Tuple[float, float, float, float] = _AREA


def find_map(order_path: Path, grids: Dict[str, str]) -> Optional[Base]:
    """The map page of a PDF order that shows the most stated grids."""
    if Path(order_path).suffix.lower() != ".pdf":
        return None
    import pdfplumber

    best = None
    with pdfplumber.open(str(order_path)) as pdf:
        for number, page in enumerate(pdf.pages, 1):
            fit = fit_page_grid(page.extract_words(), page.width, page.height)
            if not fit or not fit.squares_are_square:
                continue
            spots = {}
            for name, text in grids.items():
                grid = parse_grid(text)
                if not grid:
                    continue
                # Grid labels may have been unwrapped past a 100km line.
                for de in (0, 100, -100):
                    for dn in (0, 100, -100):
                        x, y = fit.grid_to_page(grid[0] + de, grid[1] + dn)
                        if 0 <= x <= page.width and 0 <= y <= page.height:
                            spots[name] = (x, y)
            if spots and (not best or len(spots) > len(best[0])):
                best = (spots, number, page.width, page.height)
        if not best:
            return None
        spots, number, width, height = best
        buffer = io.BytesIO()
        pdf.pages[number - 1].to_image(resolution=150).original.save(buffer, format="PNG")

    left, top, max_w, max_h = _AREA
    scale = min(max_w / width, max_h / height)
    box = (left, top, width * scale, height * scale)
    return Base(f"Background: map on page {number} of the order.", list(spots),
                lambda n: (left + spots[n][0] * scale, top + spots[n][1] * scale)
                if n in spots else None, buffer.getvalue(), box)


def plot_grids(grids: Dict[str, str]) -> Base:
    """No map: plot the stated grids relative to each other, north up."""
    points = {n: parse_grid(g) for n, g in grids.items()}
    points = {n: p for n, p in points.items() if p}
    if not points:
        return Base("NO MAP and no stated grids. Place everything from your map.", [], lambda n: None)
    es, ns = [p[0] for p in points.values()], [p[1] for p in points.values()]
    left, top, w, h = _AREA
    scale = min((w - 2) / max(max(es) - min(es), 0.2), (h - 2) / max(max(ns) - min(ns), 0.2))
    mid_e, mid_n = (max(es) + min(es)) / 2, (max(ns) + min(ns)) / 2

    def place(name):
        if name not in points:
            return None
        e, n = points[name]
        return left + w / 2 + (e - mid_e) * scale, top + h / 2 - (n - mid_n) * scale

    return Base("NO MAP BACKGROUND. Stated grids plotted relative to each other, north up.",
                list(points), place)


def _slide(title: str, base: Optional[Base] = None):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(11), Inches(8.5)
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    pen = _Pen(slide)
    pen.text(0.3, 0.25, 7.6, 0.35, title, 18, True)
    pen.text(_SIDE_X, 0.28, 2.6, 0.3, "DRAFT - correct before briefing", 10, True, RED, PP_ALIGN.RIGHT)
    if base:
        if base.image:
            left, top, w, h = base.box
            slide.shapes.add_picture(io.BytesIO(base.image), Inches(left), Inches(top),
                                     Inches(w), Inches(h))
        pen.shape(MSO_SHAPE.RECTANGLE, *_AREA, BLACK, 1)
        pen.text(0.3, 8.0, 7.6, 0.3, base.note, 9, color=GREY)
    return prs, pen


def _measure(pen: _Pen, xy, name):
    pen.shape(MSO_SHAPE.OVAL, xy[0] - 0.4, xy[1] - 0.25, 0.8, 0.5, BLACK, 1.75)
    pen.text(xy[0] - 0.55, xy[1] + 0.27, 1.1, 0.2, name, 9, True, align=PP_ALIGN.CENTER)


def _side(pen: _Pen, blocks: Sequence[Tuple[str, str]], top=1.0):
    lines = []
    for heading, body in blocks:
        lines += [(heading, 10, True), (body, 9, False), (" ", 6, False)]
    pen.text(_SIDE_X, top, 2.6, 8.1 - top, lines)


def _short(text: str, limit: int = 170) -> str:
    text = " ".join(text.split())
    return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + " [...]"


def _terrain(order_text: str) -> List[Tuple[str, str]]:
    flat = " ".join(order_text.split())
    names = [("Obstacles", "Obstacles"), ("Avenues of approach", r"Avenues? of Approach"),
             ("Key terrain", r"Key terrains?"), ("Observation and fields of fire",
                                                r"Observation and Fields? of Fires?"),
             ("Cover and concealment", r"Cover and Concealment")]
    ends = "|".join(p + r"\s*:" for _, p in names)
    out = []
    for label, pattern in names:
        m = re.search(rf"{pattern}\s*:\s*(.+?)(?=(?:{ends})|\(\d+\)|\b[a-z]\. \(U\)|$)", flat, re.I)
        out.append((label, _short(m.group(1)) if m else "Not stated. Add from the map."))
    return out


def render_gtao(order_text: str, base: Base, out_path: str) -> str:
    prs, pen = _slide("GRAPHIC TERRAIN ANALYSIS OVERLAY", base)
    for name in base.names:
        _measure(pen, base.place(name), name)
    _side(pen, _terrain(order_text))
    prs.save(out_path)
    return out_path


def _site_objective(site: str, order_text: str) -> Optional[str]:
    """The objective an order names a place as, e.g. "Granary (OBJ OAK)"."""
    key = r"\s+".join(re.escape(w.rstrip("s")) + "s?" for w in site.split()[:2])
    m = re.search(key + r"[^().]{0,25}\((OBJ [A-Z]+)\)", " ".join(order_text.split()), re.I)
    return m.group(1).upper() if m else None


def render_sittemp(plan: CoaPlan, order_text: str, base: Base, out_path: str) -> str:
    prs, pen = _slide("ENEMY SITUATION TEMPLATE", base)
    for name in base.names:
        _measure(pen, base.place(name), name)
    unplaced = []
    used: Dict[str, int] = {}
    for u in plan.units:
        name = next((o for o in (_site_objective(s, order_text) for s in u.sites)
                     if o and base.place(o)), None)
        if not name:
            unplaced.append(u)
            continue
        x, y = base.place(name)
        x += 0.65 * used.get(name, 0)
        used[name] = used.get(name, 0) + 1
        _unit(pen, x, y, 0.5, u.echelon, u.reinforced)
        pen.text(x - 0.8, y + 0.3, 1.6, 0.35,
                 [(f"{u.role} {u.task}", 9, True), (name, 8, False)], align=PP_ALIGN.CENTER)
    blocks = []
    if unplaced:
        blocks.append(("PLACE THESE YOURSELF (no grid stated)", ""))
        blocks += [(f"{u.role}: {u.task} {', '.join(u.sites)}", "") for u in unplaced]
    blocks.append(("Decisive point", plan.decisive_point))
    if plan.reserve:
        blocks.append(("Reserve", f"From {plan.reserve.location}, {plan.reserve.timing}"))
    blocks.append(("Add from your analysis", "Weapon ranges, engagement areas, obstacles, timing"))
    top = 1.0
    if unplaced:
        for i, u in enumerate(unplaced):
            _unit(pen, 8.4 + 0.7 * i, 7.3, 0.5, u.echelon, u.reinforced)
            pen.text(8.1 + 0.7 * i, 7.65, 0.6, 0.2, u.role, 8, True, align=PP_ALIGN.CENTER)
    _side(pen, blocks, top)
    prs.save(out_path)
    return out_path


def render_som(plan: CoaPlan, base: Base, out_path: str) -> str:
    prs, pen = _slide("FRIENDLY SCHEME OF MANEUVER", base)
    objective = plan.units[0].sites[0]
    spot = base.place(objective)
    if spot:
        x, y = spot
    else:
        x, y = 4.1, 3.0
    _measure(pen, (x, y), objective if spot else f"{objective} (grid not stated)")
    left, top, w, h = _AREA
    low = min(y + 2.0, top + h - 0.5)
    for u, dx, dy in zip(plan.units, (0, -1.9, 1.9), (0, -0.7, -0.7)):
        ux = min(max(x + dx, left + 0.5), left + w - 0.75)
        uy = min(max(low + dy, top + 0.4), top + h - 0.4)
        friendly_unit(pen, ux, uy, 0.55, u.role)
        pen.line(ux, uy - 0.25, x + dx * 0.2, y + 0.3, BLUE, 5 if u.role == "ME" else 2,
                 u.role != "ME", True)
    _side(pen, [(f"PHASE {p.number}: {p.name}", _short(p.action)) for p in plan.phases]
          + [("Positions are proposed", "Move units to real routes and positions on your map.")])
    prs.save(out_path)
    return out_path


def render_sosra(plan: CoaPlan, out_path: str) -> str:
    prs, pen = _slide(f"SOSRA - {plan.units[0].sites[0]}")
    rows = [
        ("STEP", "ELEMENT (proposed)", "TASK", "TRIGGER", "SIGNAL"),
        ("Suppress", "SE1", "Support by fire on enemy covering the obstacle", "", ""),
        ("Obscure", "Company / mortars if available", "Smoke to screen the breach site", "", ""),
        ("Secure", "SE2", "Secure near side of the obstacle and flank", "", ""),
        ("Reduce", "ME breach team", "Open and mark a lane", "", ""),
        ("Assault", "ME assault element", f"Assault through onto {plan.units[0].sites[0]}", "", ""),
    ]
    table = pen.shapes.add_table(len(rows), 5, Inches(0.3), Inches(1.2), Inches(10.4),
                                 Inches(4.2)).table
    for i, width in enumerate((1.4, 2.2, 3.4, 1.7, 1.7)):
        table.columns[i].width = Inches(width)
    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            table.cell(r, c).text = value
    pen.text(0.3, 5.8, 10.4, 1.2, [
        ("Fill in the trigger and signal for each step, and the obstacle location.", 11, True),
        ("The battalion order does not give a breach plan. Elements and tasks are proposed.", 10, False)])
    prs.save(out_path)
    return out_path


def render_warno(warno, company: str, out_path: str) -> str:
    prs, pen = _slide(f"WARNING ORDER - {company}")
    top = 0.95
    for s in warno:
        body = _short(s.body.replace("**", ""), 380) if s.body.strip() else "NOT YET WRITTEN - complete before issuing."
        pen.text(0.3, top, 10.4, 0.2, s.heading.replace("WARNO - ", "").upper(), 11, True)
        pen.text(0.3, top + 0.22, 10.4, 0.9, body, 9)
        top += 1.22
    prs.save(out_path)
    return out_path
