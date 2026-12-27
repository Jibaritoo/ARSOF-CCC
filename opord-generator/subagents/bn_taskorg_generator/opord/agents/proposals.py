"""Draft proposals for the sections a company commander would write.

These were previously left as blank checklists on the reasoning that
the scheme of maneuver is the judgment the schoolhouse certifies. The
SME overruled that: the tool should draft a proposal.

ADR-005's RECOMMENDED tier is exactly this -- "the system's own reasoned
judgment, a proposal to accept, modify or reject". So every section here
is RECOMMENDED, never CONFIRMED, carries the derivation that produced
it, and keeps its review checklist alongside the draft. The student
corrects a draft instead of facing a blank page, and still has to check
each point.

NOTHING HERE IS INVENTED FROM NOTHING. Every proposal is derived from
material already extracted and cited: the battalion's task list for this
company, the battalion mission's time and purpose, the enemy composition
and the most likely enemy course of action. Where the material for a
field is absent, the field says so rather than being filled with
plausible prose.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List, Optional

# Doctrinal tactical mission tasks, longest first so "support by fire"
# matches before "support".
_TASK_VERBS = [
    "support by fire", "attack by fire", "seize", "destroy", "secure", "clear",
    "retain", "occupy", "block", "fix", "isolate", "breach", "suppress",
    "neutralize", "defeat", "disrupt", "canalize", "contain", "turn",
    "screen", "guard", "cover", "defend", "attack",
]

_MOVEMENT_WORDS = ("order of movement", "move along", "link up", "fpol",
                   "receive", "integrate", "establish lane")


@dataclass
class Derivation:
    text: str
    sources: List[str] = field(default_factory=list)
    gaps: List[str] = field(default_factory=list)


# A control measure and its grid as an order writes them, e.g.
# "OBJ BEARS (17S PU 9369 8074)". Whitespace is normalised before
# matching because a grid routinely wraps across a line break -- on the
# real order OBJ COLTS reads "17S PU\n9285 8027".
_GRID_RE = re.compile(
    r"\b(OBJ|ATK|CP|PL|AA|LOA|TRP)\s+([A-Z][A-Z0-9]*(?:\s+[A-Z0-9]+)?)\s*"
    r"\(\s*((?:\d{1,2}[A-Z]\s*)?[A-Z]{2}\s*\d{3,5}\s*\d{3,5})\s*\)",
    re.IGNORECASE,
)


def control_measure_grids(order_text: str) -> dict:
    """Map control measure names to the grids the order states for them.

    A mission statement names WHERE, and a grid is how an order states
    it. The objectives' grids sit in the Area of Operations paragraph,
    not in the task list, so they have to be looked up separately.
    """
    flat = " ".join(order_text.split())
    out = {}
    for m in _GRID_RE.finditer(flat):
        name = f"{m.group(1).upper()} {m.group(2).strip().upper()}"
        out[name] = " ".join(m.group(3).split())
    return out


def _with_grid(task: str, grids: dict) -> str:
    """Append the stated grid to the control measure a task names."""
    if not grids:
        return task
    for name, grid in sorted(grids.items(), key=lambda kv: -len(kv[0])):
        pattern = re.escape(name).replace(r"\ ", r"\s+")
        m = re.search(rf"\b{pattern}\b", task, re.IGNORECASE)
        if m and f"({grid}" not in task:
            return task[: m.end()] + f" ({grid})" + task[m.end():]
    return task


def _numbered_tasks(tasks_body: str) -> List[str]:
    out = []
    for raw in tasks_body.splitlines():
        line = raw.strip()
        m = re.match(r"^\d+\s*[-.)]\s*(.+)$", line)
        if m:
            out.append(m.group(1).strip())
        elif out and line and not re.match(r"^\(U\)", line):
            out[-1] = f"{out[-1]} {line}"  # wrapped continuation
    return out


def _tactical_tasks(tasks: List[str]) -> List[str]:
    return [t for t in tasks if any(re.search(rf"\b{v}\b", t, re.I) for v in _TASK_VERBS)]


def _essential_task(tasks: List[str]) -> Optional[str]:
    """The first doctrinal tactical task in the battalion's list.

    Order matters: a battalion lists a company's tasks in execution
    sequence, so the first task carrying a tactical mission verb is the
    one the rest of the scheme builds toward.
    """
    tactical = _tactical_tasks(tasks)
    return tactical[0] if tactical else None


def _timing(bn_mission: str) -> Optional[str]:
    m = re.search(r"\b(NLT|NET)\s+(\d{6}[A-Z]?[A-Z]{3}\d{2,4}X?)", bn_mission, re.I)
    return f"{m.group(1).upper()} {m.group(2)}" if m else None


def _purpose(bn_mission: str) -> Optional[str]:
    m = re.search(r"\b(?:in order to|IOT)\s+(.+?)(?:\.|$)", bn_mission, re.I | re.S)
    return " ".join(m.group(1).split()) if m else None


def _role(tasks_heading_line: str) -> Optional[str]:
    m = re.search(r"\((ME|SE\d|Sustaining Effort)\)", tasks_heading_line, re.I)
    return m.group(1).upper() if m else None


def mission_statement(
    company_name: str,
    tasks_body: str,
    bn_mission: str,
    role: Optional[str] = None,
    grids: Optional[dict] = None,
) -> Derivation:
    """Compose the 5 W's from the battalion's task and purpose.

    A company mission statement is not original invention -- it is the
    battalion's assigned task plus the battalion's purpose, stated in
    one sentence. That is derivable.
    """
    tasks = _numbered_tasks(tasks_body)
    task = _essential_task(tasks)
    when = _timing(bn_mission)
    why = _purpose(bn_mission)

    sources, gaps = [], []
    if task:
        sources.append("essential task: first doctrinal tactical task in the battalion's list")
        located = _with_grid(task, grids or {})
        if located != task:
            task = located
            sources.append("grid: the objective's grid as stated in the order")
        else:
            gaps.append("The order states no grid for this objective -- supply the WHERE.")
    else:
        gaps.append("No doctrinal tactical task found in the battalion's task list -- "
                    "state the essential task yourself.")
    if when:
        sources.append("time: from the battalion mission statement")
    else:
        gaps.append("The battalion mission states no NLT/NET time -- supply the when.")
    if why:
        sources.append("purpose: the battalion mission's in-order-to clause")
    else:
        gaps.append("The battalion mission states no in-order-to clause -- supply the why.")

    who = f"{company_name}{f' ({role})' if role else ''}"
    # The battalion writes its task list with a capitalised verb
    # ("Seize OBJ BEARS"); mid-sentence it reads as prose.
    task_text = task[0].lower() + task[1:] if task else "[ESSENTIAL TASK]"
    parts = [who, "attacks to", task_text]
    if when:
        parts.append(when)
    parts.append(f"in order to {why}" if why else "in order to [PURPOSE]")
    text = " ".join(p for p in parts if p).replace("  ", " ").strip()
    if not text.endswith("."):
        text += "."
    return Derivation(text=text, sources=sources, gaps=gaps)


def commanders_intent(tasks_body: str, bn_intent: str, bn_mission: str) -> Derivation:
    tasks = _numbered_tasks(tasks_body)
    tactical = _tactical_tasks(tasks)
    why = _purpose(bn_mission)

    end_state = None
    m = re.search(r"End\s*State\s*:?\s*(.+?)(?:\n\s*\n|$)", bn_intent, re.I | re.S)
    if m:
        end_state = " ".join(m.group(1).split())

    lines = ["**Expanded purpose.** " + (why.capitalize() if why else "[Supply the purpose.]")]
    lines.append("")
    lines.append("**Key tasks.**")
    if tactical:
        lines += [f"- {t}" for t in tactical]
    else:
        lines.append("- [Supply key tasks.]")
    lines.append("")
    lines.append("**End state.** " + (end_state or "[Supply the end state: friendly, enemy, "
                                                  "terrain and civil conditions.]"))

    sources = ["key tasks: the tactical tasks in the battalion's list for this company"]
    if why:
        sources.append("expanded purpose: the battalion mission's in-order-to clause")
    if end_state:
        sources.append("end state: the battalion commander's stated end state")
    gaps = []
    if not end_state:
        gaps.append("The battalion end state could not be read -- the company end state is "
                    "yours to state, in friendly / enemy / terrain / civil terms.")
    return Derivation(text="\n".join(lines), sources=sources, gaps=gaps)


def scheme_of_maneuver(tasks_body: str, role: Optional[str] = None) -> Derivation:
    """Sequence the battalion's task list into a phased scheme.

    The battalion lists a company's tasks in execution order, so the
    list is already the skeleton of the scheme -- movement and passage
    tasks before the objective, tactical tasks at it, consolidation
    after. Phasing it is arrangement, not invention.
    """
    tasks = _numbered_tasks(tasks_body)
    if not tasks:
        return Derivation(text="[No battalion task list found for this company.]",
                          gaps=["Supply the scheme of maneuver in full."])

    tactical = _tactical_tasks(tasks)
    first_tactical = tasks.index(tactical[0]) if tactical else len(tasks)
    last_tactical = tasks.index(tactical[-1]) if tactical else len(tasks)

    movement = tasks[:first_tactical]
    actions = tasks[first_tactical:last_tactical + 1]
    consolidation = tasks[last_tactical + 1:]

    lines = []
    if role:
        lines += [f"This company is the {role}.", ""]
    lines.append("**Phase 1 - Movement and passage.**")
    lines += [f"{i}. {t}" for i, t in enumerate(movement, 1)] or ["1. [No movement tasks assigned.]"]
    lines.append("")
    lines.append("**Phase 2 - Actions on the objective.**")
    lines += [f"{i}. {t}" for i, t in enumerate(actions, 1)] or ["1. [No tactical tasks assigned.]"]
    lines.append("")
    lines.append("**Phase 3 - Consolidation and reorganization.**")
    lines += [f"{i}. {t}" for i, t in enumerate(consolidation, 1)] or \
             ["1. [No follow-on tasks assigned - state consolidation yourself.]"]

    return Derivation(
        text="\n".join(lines),
        sources=["phasing: the battalion's task list for this company, in its stated order"],
        gaps=[
            "Platoon-level task and purpose is NOT derivable from the battalion order - "
            "assign each subordinate element its own task and purpose.",
            "SOSRA for each obstacle is yours to plan.",
            "Branches and sequels tied to the threat decision points are yours to plan.",
        ],
    )


def coa_statement(tasks_body: str, bn_mission: str, role: Optional[str] = None) -> Derivation:
    tasks = _numbered_tasks(tasks_body)
    tactical = _tactical_tasks(tasks)
    why = _purpose(bn_mission)
    decisive = tactical[0] if tactical else None

    lines = [
        "**Form of maneuver.** [State it - the battalion order does not assign one.]",
        "",
        f"**Decisive point.** {decisive or '[Supply.]'}"
        + ("  (proposed: the company's first assigned tactical task)" if decisive else ""),
        "",
        f"**Main effort.** {'This company is the ME.' if role == 'ME' else '[Which element, and why.]'}",
        "",
        "**Supporting efforts.** [Assign each element a task and purpose.]",
        "",
        f"**Purpose of fires.** [How fires enable the decisive operation"
        + (f', in order to {why}.' if why else '.') + "]",
        "",
        "**Acceptable risk.** [State it.]",
    ]
    return Derivation(
        text="\n".join(lines),
        sources=["decisive point proposed from the company's first assigned tactical task"],
        gaps=["Form of maneuver, supporting efforts, fires and risk are the commander's - "
              "the battalion order assigns none of them to this company."],
    )


def hvtl(enemy_composition: str, mlcoa: str) -> Derivation:
    """Propose high-value targets from stated enemy capability.

    Only systems the order actually names are listed. A target list is
    worthless if it includes equipment the enemy was never said to have.
    """
    candidates = [
        ("mortar", "Indirect fire - mortar tubes and crews"),
        ("drone", "UAS used for IDF spotting and reconnaissance"),
        ("jammer", "Electronic warfare / jamming system"),
        ("optima", "Optima-3 GPS/GLONASS jammer"),
        ("r-330", "R-330Zh cellular and satellite jammer"),
        ("sniper", "Sniper teams"),
        ("svd", "SVD-equipped designated marksmen"),
        ("rpg", "RPG gunners"),
        ("pkm", "PKM medium machine guns"),
        ("ied", "IED emplacement teams"),
        ("c2", "Command and control nodes"),
        ("commander", "Key leaders and commanders"),
    ]
    haystack = f"{enemy_composition}\n{mlcoa}".lower()
    found = [label for key, label in candidates if key in haystack]

    if not found:
        return Derivation(
            text="[No enemy systems named in the extracted composition - build the HVTL "
                 "from the threat template.]",
            gaps=["Nothing in the order's enemy composition to propose from."],
        )
    lines = ["Proposed from systems the battalion order actually names:", ""]
    lines += [f"- {f}" for f in found]
    return Derivation(
        text="\n".join(lines),
        sources=["enemy composition and most likely COA, as extracted"],
        gaps=["Rank these by the effect losing each would have on the enemy COA - "
              "that ranking is yours."],
    )


# --- threat proposals --------------------------------------------------------

# Indicators per warfighting function. An order rarely labels the threat's
# C2, sustainment or protection explicitly, but it routinely states the
# systems and behaviours that constitute them -- so they are derivable
# from the composition and capability text already extracted.
_WFF_INDICATORS = {
    "Command and Control": [
        ("advisor", "Foreign advisors providing command support"),
        ("social media", "Social media used for disinformation and messaging"),
        ("jam", "Electronic warfare used to deny friendly communications"),
        ("r-330", "R-330Zh jamming cellular and satellite communication"),
        ("optima", "Optima-3 GPS/GLONASS jamming"),
        ("cell", "Cellular organisation - cells operating semi-independently"),
        ("commander", "Key commanders released and driving operations"),
    ],
    "Sustainment": [
        ("cache", "Pre-positioned supply caches"),
        ("class iv", "Class IV (barrier material) stocks"),
        ("class v", "Class V (ammunition) stocks"),
        ("local population", "Resupply drawn from the local population"),
        ("local resource", "Reliance on available local resources"),
        ("airport", "Logistics node at the airport"),
    ],
    "Protection": [
        ("2s6m", "2S6M air defense system (8km) protecting against aircraft"),
        ("air defense", "Air defense coverage over the objective"),
        ("concrete wall", "Concrete walls fortifying occupied structures"),
        ("rubble", "Stairwells and doorways blocked with rubble and wire"),
        ("booby trap", "Booby traps with anti-handling devices"),
        ("ied", "IEDs emplaced to disrupt movement"),
        ("strong point", "Strong points anchoring the defense"),
    ],
}


def threat_warfighting_function(name: str, source_text: str) -> Derivation:
    """Propose a threat WFF from what the order states about the enemy."""
    hay = source_text.lower()
    found = [label for key, label in _WFF_INDICATORS.get(name, []) if key in hay]

    if not found:
        return Derivation(
            text=f"[The order states nothing that bears on threat {name}.]",
            gaps=[f"Build threat {name} from the threat template and terrain; "
                  "the battalion order offers nothing to propose from."],
        )
    lines = [f"Proposed from what the order states about the enemy:", ""]
    lines += [f"- {f}" for f in found]
    return Derivation(
        text="\n".join(lines),
        sources=["enemy composition and capability text, as extracted"],
        gaps=[f"Confirm each against the threat template, and state the effect on "
              f"friendly forces."],
    )


def mdcoa(mlcoa: str, area_of_interest: str, composition: str) -> Derivation:
    """Propose a most-dangerous COA by departing from the most likely one.

    The MDCOA is distinguished from the MLCOA by the risk the enemy must
    accept, so the proposal is built from the reinforcement and massing
    capability the order states -- that is what the enemy would have to
    commit, and committing it is the risk.
    """
    hay = f"{area_of_interest}\n{composition}".lower()

    reinforcement = None
    m = re.search(r"reinforce[^.]*?within\s+([\d\-\s]+(?:minutes?|hours?))[^.]*?\.", hay)
    if m:
        reinforcement = " ".join(m.group(0).split())

    lines = []
    if mlcoa.strip():
        lines += ["**Departure from the most likely COA.** The MLCOA has the enemy holding "
                  "what they have. The most dangerous version has them committing what they "
                  "are holding back.", ""]
    lines.append("**Proposed MDCOA.** Rather than remain in the area defense, the enemy "
                 "reinforces the decisive point and counterattacks the main effort at its "
                 "most exposed moment.")
    lines.append("")
    if reinforcement:
        lines += ["**Why it is available to them.** The order states: " + reinforcement, ""]
    lines += [
        "**Why they would do it.** [Their motive - state it.]",
        "",
        "**Why they would not.** Committing the reserve forfeits the depth the area "
        "defense depends on. That is the risk that makes this the riskiest COA.",
        "",
        "**Trigger.** [Which friendly action sets this off - name it so the plan can avoid it.]",
        "",
        "**Indicators.** A change in enemy composition and disposition: the reserve leaving "
        "its staging location, strong points thinning, movement toward the decisive point.",
    ]
    gaps = [
        "The motive and the trigger are yours to state - the order does not give them.",
        "Tie this to a decision point and say what the plan branches to.",
    ]
    if not reinforcement:
        gaps.append("The order states no reinforcement timeline; confirm what the enemy "
                    "can commit and how quickly.")
    sources = ["departure from the extracted most likely COA"]
    if reinforcement:
        sources.append("reinforcement capability stated in the Area of Interest")
    return Derivation(text="\n".join(lines), sources=sources, gaps=gaps)
