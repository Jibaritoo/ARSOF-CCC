"""Slice 8 -- fill a threat CoaPlan from what the order states.

Extraction only. The order's enemy course of action names the type of
defense, the decisive point, and each platoon's task, purpose and place.
Position on the page follows from the flank a supporting effort is said
to protect. Anything the order does not place is left to the student.
"""

from __future__ import annotations

import re
from typing import Dict, List, Optional, Tuple

from ..graphics.coa_plan import (
    DEFAULT_PHASES,
    CoaPlan,
    SketchPhase,
    SketchReserve,
    SketchUnit,
)
from ._extraction import cite
from .proposals import control_measure_grids

# The matrix states enemy actions against the four friendly phases. The
# SME phases the threat in three, so its cells fold together like this.
_FOLD = {1: (1,), 2: (2, 3), 3: (4,)}

_ME_AT = (0.5, 0.35)
_REACH = (0.33, 0.42)

_UNIT_RE = re.compile(
    r"\b(?:One|An?)\s+(?:\w+\s+)?(squad|platoon|company|battalion)\s*(\(\+\))?,\s*(?:the\s+)?"
    r"(ME|SE\d),\s*(\w+?)s\s+(.+?)\s+IOT\s+(.+?)\.", re.IGNORECASE)


def _flat(text: str) -> str:
    return " ".join(text.replace("\u2019", "'").split())


def _sites(place: str) -> List[str]:
    """"IVO the radio tower and granary" -> two named places."""
    place = re.sub(r"^(?:IVO\s+)?(?:of\s+)?(?:the\s+)?", "", place, flags=re.IGNORECASE)
    place = re.sub(r"\s*\([^)]*\)", "", place)
    parts = re.split(r"\s+and\s+(?:the\s+)?", place)
    return [" ".join(w if w.isupper() else w.capitalize() for w in p.split()) for p in parts if p]


def _direction(purpose: str) -> Optional[Tuple[int, int]]:
    m = re.search(r"\b(north|south)?(east|west)?ern flank", purpose, re.IGNORECASE)
    if not m or not (m.group(1) or m.group(2)):
        return None
    dx = {"east": 1, "west": -1}.get((m.group(2) or "").lower(), 0)
    dy = {"south": 1, "north": -1}.get((m.group(1) or "").lower(), 0)
    return dx, dy


def _grid_of(site: str, order: str, grids: dict) -> Optional[Tuple[int, int]]:
    """(easting, northing) of a named place, through the objective the
    order names it as, e.g. "Industrial Yards (OBJ COLTS)"."""
    key = r"\s+".join(re.escape(w.rstrip("s")) + "s?" for w in site.split()[:2])
    m = re.search(key + r"[^().]{0,25}\((OBJ [A-Z]+)\)", order, re.IGNORECASE)
    grid = re.search(r"(\d{4})\s*(\d{4})$", grids.get(m.group(1).upper(), "")) if m else None
    return (int(grid.group(1)), int(grid.group(2))) if grid else None


def _reserve(flat_pages: Dict[int, str], notes: List[str]) -> Optional[SketchReserve]:
    found = []
    for n, text in flat_pages.items():
        for s in re.findall(r"[^.]*\breinforce\b[^.]*\bminutes\b[^.]*\.", text):
            t = re.search(r"(\d+\s*-\s*\d+) minutes", s)
            # The place name directly follows "from" or "at"; a greedy
            # match would swallow the rest of the sentence.
            loc = re.search(r"(?:from|at)\s+the\s+((?:[A-Z]\w+\s?)+)", s)
            ech = re.search(r"\b(squad|platoon|company)\b", s)
            if t and loc and ech:
                found.append((t.group(1), loc.group(1).strip(), ech.group(1), n))
    if not found:
        return None
    location, echelon = found[0][1], found[0][2]
    same = [f for f in found if f[1] == location]
    times = list(dict.fromkeys(f[0] for f in same))
    if len(times) > 1:
        notes.append(
            f"The order gives different reinforcement times from {location}: "
            + "; ".join(f"{t} minutes on page {n}" for t, _, _, n in same)
            + ". Both are shown. Ask battalion which is right.")
    return SketchReserve(echelon, location, " or ".join(times) + " min",
                         "; ".join(cite(f[3]) for f in same))


def build_threat_plan(
    pages: Dict[int, str],
    enemy_phases: Optional[Tuple[List[str], int]] = None,
) -> Optional[CoaPlan]:
    """The enemy's most likely COA as a plan, or None if the order does
    not state one that can be read."""
    flat_pages = {n: _flat(pages[n]) for n in sorted(pages)}
    whole = " ".join(flat_pages.values())
    start = re.search(r"Enemy Most (?:Likely|Probable) Course of Action", whole, re.IGNORECASE)
    if not start:
        return None
    coa = whole[start.end():]
    end = re.search(r"\b[a-z]\. \(U\) [A-Z]", coa)
    coa = coa[: end.start()] if end else coa
    matches = list(_UNIT_RE.finditer(coa))
    if not matches:
        return None

    page = next((n for n, t in flat_pages.items()
                 if re.search(r"Enemy Most (?:Likely|Probable) Course of Action", t, re.I)), 0)
    notes: List[str] = []
    grids = control_measure_grids(whole)

    units: List[SketchUnit] = []
    for m in matches:
        ech, plus, role, task, place, purpose = m.groups()
        units.append(SketchUnit(
            role=role.upper(), echelon=ech.lower(), task=task.lower(), purpose=purpose,
            sites=_sites(place), reinforced=bool(plus), source=cite(page)))

    me = next((u for u in units if u.role == "ME"), None)
    me_grids = [g for g in (_grid_of(s, whole, grids) for s in me.sites) if g] if me else []
    unplaced = 0
    for u in units:
        if u is me:
            u.x, u.y = _ME_AT
            continue
        where = _direction(u.purpose)
        if where is None:
            u.x, u.y = 0.15 + 0.35 * unplaced, 0.9
            unplaced += 1
            notes.append(f"The order does not say where {u.role} sits relative to the main "
                         "effort. Move it to where your analysis puts it.")
            continue
        u.x = _ME_AT[0] + where[0] * _REACH[0]
        u.y = max(0.05, _ME_AT[1] + where[1] * _REACH[1])
        g = _grid_of(u.sites[0], whole, grids) if u.sites else None
        if g and me_grids:
            east = g[0] - sum(p[0] for p in me_grids) / len(me_grids)
            north = g[1] - sum(p[1] for p in me_grids) / len(me_grids)
            if east * where[0] < 0 or -north * where[1] < 0:
                notes.append(f"{u.role}'s stated flank does not match its objective grid. "
                             "Check it against the map.")

    def grab(pattern: str) -> str:
        m = re.search(pattern, coa, re.IGNORECASE)
        return m.group(1).strip() if m else ""

    if enemy_phases:
        actions, matrix_page = enemy_phases
        phases = [
            SketchPhase(
                i, name,
                "; then ".join(a for a in (actions[f - 1] for f in _FOLD[i]) if a)
                or "Not stated in the order",
                cite(matrix_page), " and ".join(str(f) for f in _FOLD[i]))
            for i, name in enumerate(DEFAULT_PHASES["threat"], 1)]
    else:
        phases = [SketchPhase(i, name, "Not stated in the order")
                  for i, name in enumerate(DEFAULT_PHASES["threat"], 1)]

    ladder = {"squad": "platoon", "platoon": "company", "company": "battalion",
              "battalion": "brigade"}
    return CoaPlan(
        side="threat",
        parent_echelon=ladder[units[0].echelon],
        form=grab(r"by conducting an? (.+? defense|defense [a-z ]+?)\b"),
        purpose=grab(r"operation is to (.+?)\."),
        decisive_point=grab(r"decisive point is (?:the )?(.+?)\."),
        decisive_why=grab(r"This is decisive because (?:it )?(.+?)\."),
        units=units, phases=phases, decisive_phase=2, reserve=_reserve(flat_pages, notes),
        strong_points=bool(re.search(r"strong points?", coa, re.IGNORECASE)),
        source=cite(page), notes=notes,
    )
