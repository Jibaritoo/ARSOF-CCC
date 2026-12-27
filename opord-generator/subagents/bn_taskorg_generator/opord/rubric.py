"""Slice 6 -- Rubric Compliance, checked against the certifying instrument.

Source: SOF Captains Career Course, Company Operations Order Evaluation
Sheet (NOV23) v8 -- the grade sheet in
`TLPinit-context-master/resources/reference/`.

THIS IS A PRESENCE/ABSENCE FLAGGER, NOT A SCORER, and that is a design
decision rather than an unfinished feature (agent-design.md #6).

Scoring stays entirely with the instructor, because the grading is
deliberately fractional and subjective: a missed sub-item is a quarter-
or half-point judgment, not all-or-nothing. A tool that produced a
number would be inventing a precision the instrument does not have, and
a student would optimise against the number instead of the plan. Point
values are carried here only so a student can see what a block is
worth, never summed into a result.

It also does not gate assembly. It reports to the STUDENT before they
brief.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Sequence

from .models import CompanyOPORD, Paragraph

_SHEET = "SOF CCC Company OPORD Evaluation Sheet (NOV23) v8"


@dataclass(frozen=True)
class RubricBlock:
    number: int
    title: str
    points: str                    # as written on the sheet, e.g. "GTAO: 2 / Analysis: 5"
    paragraph: Optional[Paragraph]
    keywords: Sequence[str]        # matched case-insensitively against section headings

    @property
    def source(self) -> str:
        return f"{_SHEET}, block {self.number}"


# The 18 graded blocks, transcribed from the sheet in its own order.
BLOCKS: List[RubricBlock] = [
    RubricBlock(1, "WARNO (Step 2 TLPs - Issue a Warning Order)", "3", None,
                ("warno", "warning order")),
    RubricBlock(2, "Introduction, Task Org", "1", Paragraph.SITUATION,
                ("task org", "introduction", "attachment", "detachment")),
    RubricBlock(3, "Situation - Area of Operations (Step 1 IPB)", "3", Paragraph.SITUATION,
                ("area of operations", "area of interest", "area of influence")),
    RubricBlock(4, "Terrain Analysis (OAKOC) (Step 2 IPB)", "GTAO: 2 / Analysis: 5",
                Paragraph.SITUATION, ("terrain", "oakoc")),
    RubricBlock(5, "Weather Analysis (VWPCT/H) (Step 2 IPB)", "2", Paragraph.SITUATION,
                ("weather", "visibility", "bmnt")),
    RubricBlock(6, "Civil Analysis (Step 2 IPB)", "3", Paragraph.SITUATION,
                ("civil", "ascope", "sweat")),
    RubricBlock(7, "Enemy Forces - Evaluate the Threat (Step 3 IPB)", "1", Paragraph.SITUATION,
                ("enemy forces", "evaluate the threat", "composition")),
    RubricBlock(8, "Determine Threat Course of Action (Step 4 IPB)", "Data: 5 / Sketch: 2",
                Paragraph.SITUATION, ("threat course of action", "threat coa",
                                      "most likely", "most dangerous")),
    RubricBlock(9, "Enemy Concept of Operations", "2", Paragraph.SITUATION,
                ("enemy concept", "threat concept")),
    RubricBlock(10, "Situation Template", "8", Paragraph.SITUATION,
                ("situation template", "sittemp")),
    RubricBlock(11, "Friendly Forces - Higher Mission, Intent, Concept", "1", Paragraph.SITUATION,
                ("friendly forces", "higher", "two echelons")),
    RubricBlock(12, "Mission - Mission Statement", "3", Paragraph.MISSION,
                ("mission statement", "mission")),
    RubricBlock(13, "Execution - Commander's Intent", "6", Paragraph.EXECUTION,
                ("commander's intent", "commanders intent", "end state", "key tasks")),
    RubricBlock(14, "Course of Action Statement", "Data: 5 / Sketch: 2", Paragraph.EXECUTION,
                ("course of action statement", "coa statement")),
    RubricBlock(15, "Scheme of Movement and Maneuver", "17", Paragraph.EXECUTION,
                ("scheme of movement", "scheme of maneuver")),
    RubricBlock(16, "Sustainment (PARA 4)", "3", Paragraph.SUSTAINMENT,
                ("sustainment", "supply", "casualty", "medical evacuation")),
    RubricBlock(17, "Command & Control (PARA 5)", "3", Paragraph.COMMAND_AND_SIGNAL,
                ("command", "signal", "succession", "pace")),
    RubricBlock(18, "Overall Briefing Techniques", "3", None,
                ("briefing",)),
]

# -10 points each if missing, checked by the instructor before the brief.
REQUIRED_GRAPHICS: List[str] = [
    "WARNO", "GTAO", "ENY COA SKETCH", "ENY SITTEMP",
    "FF COA SKETCH", "FF SOM", "SOSRA",
]
GRAPHIC_PENALTY = "-10 points each"

# -31 points, automatic NO-GO. Recorded so a student sees the condition;
# whether either occurred is an instructor judgment, never the tool's.
NO_GO_CONDITIONS: List[str] = [
    "FRATRICIDE",
    "Decisive point not reached in 60 minutes",
]
NO_GO_PENALTY = "-31 points, automatic NO-GO"


@dataclass
class RubricReport:
    present: List[RubricBlock] = field(default_factory=list)
    # A block whose section exists but is still awaiting the commander's
    # own judgment. Counting these as addressed told a student their
    # 17-point scheme of maneuver was done when it was an empty prompt
    # list -- the exact opposite of what a gap-finder is for.
    pending: List[RubricBlock] = field(default_factory=list)
    missing: List[RubricBlock] = field(default_factory=list)
    missing_graphics: List[str] = field(default_factory=list)
    present_graphics: List[str] = field(default_factory=list)

    @property
    def is_scored(self) -> bool:
        """Always False. Kept explicit so no caller mistakes this for a grade."""
        return False


def check(order: CompanyOPORD) -> RubricReport:
    """Flag which graded blocks and required graphics are present.

    Matching is by keyword against section headings -- coarse on
    purpose. A block flagged present means something addressing it
    exists, never that it is adequate. Adequacy is the instructor's call.
    """
    graphics = [g.upper() for g in order.graphics]
    grouped = order.by_paragraph()

    report = RubricReport()
    for block in BLOCKS:
        # Match only within the block's own paragraph when it declares
        # one. Searching every heading let threat sections satisfy
        # friendly blocks -- "Threat Warfighting Function - Sustainment"
        # marked block 16 (Sustainment, Para 4) present, which would
        # tell a student their Para 4 was done when it did not exist.
        scope = grouped[block.paragraph] if block.paragraph else order.sections
        scope = list(scope) + list(order.warno)
        # The sheet grades the COMPANY's order. Sections holding the
        # battalion's own intent, concept or scheme are extracted
        # context the student reasons from, not their product -- and
        # counting them marked blocks 13 and 15 complete while the
        # company's own intent and scheme of maneuver were still empty.
        scope = [s for s in scope if not s.heading.lower().startswith("battalion")]
        hits = [s for s in scope if any(k in s.heading.lower() for k in block.keywords)]

        if not hits:
            report.missing.append(block)
        elif any(s.body.strip() for s in hits):
            report.present.append(block)
        else:
            report.pending.append(block)

    for g in REQUIRED_GRAPHICS:
        (report.present_graphics if g in graphics else report.missing_graphics).append(g)

    return report


def render_report(report: RubricReport) -> str:
    lines = [
        "# Rubric Compliance Check",
        "",
        f"Checked against: {_SHEET}",
        "",
        "**This is a presence check, not a score.** A block marked present means something",
        "addressing it exists in the draft, not that it is adequate. Grading is fractional",
        "and subjective and stays with the instructor.",
        "",
        f"## Graded blocks — {len(report.present)} of {len(BLOCKS)} carry content",
        "",
    ]
    if report.pending:
        lines.append("### Awaiting your input")
        lines.append("")
        lines.append("A section exists, but the judgment in it is yours to supply.")
        lines.append("")
        for b in report.pending:
            lines.append(f"- [ ] **{b.number}. {b.title}** ({b.points} pts)")
        lines.append("")
    if report.missing:
        lines.append("### Missing")
        lines.append("")
        for b in report.missing:
            lines.append(f"- [ ] **{b.number}. {b.title}** ({b.points} pts)")
        lines.append("")
    if report.present:
        lines.append("### Carrying content")
        lines.append("")
        for b in report.present:
            lines.append(f"- [x] {b.number}. {b.title} ({b.points} pts)")
        lines.append("")

    lines.append(f"## Required graphics — {GRAPHIC_PENALTY}")
    lines.append("")
    for g in REQUIRED_GRAPHICS:
        mark = "x" if g in report.present_graphics else " "
        lines.append(f"- [{mark}] {g}")
    lines.append("")

    lines.append(f"## Automatic NO-GO conditions — {NO_GO_PENALTY}")
    lines.append("")
    lines.append("Instructor judgment, not checked by this tool:")
    lines.append("")
    for c in NO_GO_CONDITIONS:
        lines.append(f"- {c}")
    lines.append("")
    return "\n".join(lines)
