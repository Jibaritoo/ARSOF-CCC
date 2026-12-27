"""What a COA sketch says, as plain data (Slice 8).

This object is the seam between judgment and drawing. The order's text,
an AI step or a student can fill it in; the renderer only draws it. The
SME's rules for a good sketch live in `check()`, so they apply to every
plan no matter who wrote it.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional

# Smallest to largest, for "one level down".
ECHELON_LADDER = ["team", "squad", "platoon", "company", "battalion", "brigade"]

# The default phases for each side, from the SME (2026-12-27).
DEFAULT_PHASES = {
    "friendly": [
        "Receipt of mission",
        "Movement to the assault position",
        "Contact through the decisive point",
        "Consolidate and reorganize",
    ],
    "threat": [
        "Set up the defense",
        "Active defense",
        "Reconsolidate and reorganize",
    ],
}


@dataclass
class SketchUnit:
    role: str                      # "ME", "SE1", ...
    echelon: str
    task: str
    purpose: str
    sites: List[str] = field(default_factory=list)
    # Position on the page from 0 to 1. x runs east, y runs south.
    x: float = 0.5
    y: float = 0.5
    reinforced: bool = False
    detached_reason: str = ""      # why this unit is more than one level down
    source: str = ""


@dataclass
class SketchReserve:
    echelon: str
    location: str
    timing: str
    source: str


@dataclass
class SketchPhase:
    number: int
    name: str
    action: str
    source: str = ""
    friendly_phases: str = ""      # threat only: which friendly phases this covers


@dataclass
class CoaPlan:
    side: str                      # "threat" or "friendly"
    parent_echelon: str
    form: str
    purpose: str
    decisive_point: str
    decisive_why: str
    units: List[SketchUnit]
    phases: List[SketchPhase]
    reserve: Optional[SketchReserve] = None
    strong_points: bool = False
    decisive_phase: int = 3
    source: str = ""
    # Conflicts and cautions the reader must see.
    notes: List[str] = field(default_factory=list)

    def check(self) -> List[str]:
        """Every rule this plan breaks. An empty list means it can be drawn."""
        problems = []
        mains = [u for u in self.units if u.role == "ME"]
        if len(mains) != 1:
            problems.append(f"A sketch needs exactly one main effort; this has {len(mains)}.")
        for u in self.units:
            for name in ("task", "purpose"):
                if not getattr(u, name).strip():
                    problems.append(f"{u.role} has no {name}.")
            down = ECHELON_LADDER.index(self.parent_echelon) - ECHELON_LADDER.index(u.echelon)
            if down != 1 and not u.detached_reason:
                problems.append(
                    f"{u.role} is a {u.echelon}, {down} levels below the {self.parent_echelon}. "
                    "Draw one level down, or say why this unit is the exception.")
        if not self.form.strip():
            problems.append("The form of the offense or defense is not stated.")
        if not self.decisive_point.strip():
            problems.append("The decisive point is not stated.")
        count = len(DEFAULT_PHASES[self.side])
        if [p.number for p in self.phases] != list(range(1, count + 1)):
            problems.append(f"A {self.side} sketch shows phases 1 to {count}.")
        return problems


# What the sheet wants on a sketch that the order does not place.
THREAT_STUDENT_ITEMS = [
    "Unit boundaries",
    "Engagement areas",
    "Friendly avenues of approach into the defense",
    "Obstacles, including IED locations",
    "Observation posts and security positions",
    "Fire support control measures",
    "Phase lines, LD and LC",
    "Withdrawal routes for Phase 3",
]
