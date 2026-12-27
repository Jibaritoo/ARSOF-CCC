"""Slice 9 -- propose a friendly CoaPlan from the battalion's tasks.

The battalion gives the company its tasks and objective. It does not give
platoon tasks or a form of maneuver, so those are proposed here, using the
SME's frontal attack rule, and the plan says so.
"""

from __future__ import annotations

import re
from typing import Dict, Optional

from ..graphics.coa_plan import DEFAULT_PHASES, CoaPlan, SketchPhase, SketchUnit
from . import proposals
from ._extraction import cite
from .blue_plan import _company_tasks

_OBJECTIVE = re.compile(r"\bOBJ\s+[A-Z][A-Z0-9]+")


def build_friendly_plan(pages: Dict[int, str], company_name: str) -> Optional[CoaPlan]:
    """None when the order gives this company no tactical task on an objective."""
    got = _company_tasks(pages, company_name)
    if not got:
        return None
    tasks = proposals._numbered_tasks(got[0])
    tactical = [t for t in proposals._tactical_tasks(tasks) if _OBJECTIVE.search(t)]
    if not tactical:
        return None

    essential = tactical[0]
    objective = _OBJECTIVE.search(essential).group(0)
    verb = next(v for v in proposals._TASK_VERBS if re.search(rf"\b{v}\b", essential, re.I))
    at = tasks.index(essential)
    mission = " ".join("\n".join(pages[n] for n in sorted(pages)).split())
    why = re.search(r"2\. \(U\) Mission\..*?(?:IOT|in order to) (.+?)\.", mission, re.I)
    purpose = why.group(1) if why else "[state the purpose]"
    source = cite(got[1])

    units = [
        SketchUnit("ME", "platoon", verb, f"accomplish the company task at {objective}",
                   [objective], 0.5, 0.7, source=source),
        SketchUnit("SE1", "platoon", "support by fire", "protect the main effort's assault",
                   [objective], 0.14, 0.55, source=source),
        SketchUnit("SE2", "platoon", "suppress",
                   "keep enemy reinforcements off the main effort", [objective], 0.86, 0.55,
                   source=source),
    ]
    actions = [
        "Receive the mission, issue the WARNO and prepare",
        "; ".join(tasks[:at]) or "[No movement task stated]",
        "; ".join(tactical),
        "; ".join(tasks[tasks.index(tactical[-1]) + 1:]) or "[Plan consolidation]",
    ]
    phases = [SketchPhase(i, name, actions[i - 1], source)
              for i, name in enumerate(DEFAULT_PHASES["friendly"], 1)]
    return CoaPlan(
        side="friendly", parent_echelon="company", form="frontal attack", purpose=purpose,
        decisive_point=essential, decisive_why="is the company's essential task from battalion",
        units=units, phases=phases, decisive_phase=3, source=source,
        notes=["The form of maneuver and all platoon tasks are PROPOSED. The battalion order "
               "assigns neither.",
               "Positions are not to scale and up the page is the direction of attack, not north."],
    )


FRIENDLY_STUDENT_ITEMS = [
    "Unit boundaries", "Phase lines, LD and LC", "Assembly area and attack position",
    "Support by fire positions from the map", "Fire control measures",
    "Casualty collection points",
]
