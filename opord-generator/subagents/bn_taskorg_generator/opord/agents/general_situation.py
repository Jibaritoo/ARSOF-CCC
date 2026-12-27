"""Slice 2 -- General Situation (agent 2), Para 1 of the company order.

EXTRACTIVE, NOT GENERATIVE. A battalion order states its own situation,
and the Tomahawk Strike order states all of it under clean labels: Area
of Interest, Area of Operations, all five OAKOC aspects, a weather data
table, the general enemy situation, and enemy disposition two echelons
up and one up. None of that needs inventing, so none of it is invented.

WHAT THIS AGENT WILL NOT WRITE: the grade sheet marks terrain, weather
and civil analysis in columns -- Description, Effects on ENY, Effects
on FF, Deductions. Only the description is in the battalion order. The
effects and the deductions are the student's analysis, and producing
them here would hand over the graded thinking. Each framework section
therefore arrives populated with the confirmed description and carrying
the analysis columns as prompts.
"""

from __future__ import annotations

import re
from typing import Dict, List, Optional, Sequence

from ..models import OPORDSection, Paragraph, Tier
from ._extraction import _resolved_body, capture as _shared_capture, cite

# The five military aspects of terrain, as the grade sheet marks them
# and as the battalion order labels them.
OAKOC_ASPECTS: List[str] = [
    "Obstacles",
    "Avenues of Approach",
    "Key Terrain",
    "Observation and Fields of Fire",
    "Cover and Concealment",
]

# How each aspect appears in an order's own text. Orders vary in
# pluralisation ("Key terrains"), so each aspect carries its variants.
_OAKOC_PATTERNS: Dict[str, str] = {
    "Obstacles": r"Obstacles\s*:",
    "Avenues of Approach": r"Avenues?\s+of\s+Approach\s*:",
    "Key Terrain": r"Key\s+terrains?\s*:",
    "Observation and Fields of Fire": r"Observation\s+and\s+Fields?\s+of\s+Fires?\s*:",
    "Cover and Concealment": r"Cover\s+and\s+Concealment\s*:",
}

# Everything that can end a block, so one section never swallows the next.
_BOUNDARY = (
    r"(?:"
    + "|".join(_OAKOC_PATTERNS.values())
    + r"|^\s*[a-z]\.\s*\(U\)"
    + r"|^\s*\(\d+\)\s*\(U\)"
    + r"|^\s*\(U\)\s*ENY\s+Disposition"
    + r"|^\s*General\s+Enemy\s+Situation"
    + r"|^\s*Weather\s+Data"
    + r"|^\s*\d\.\s*\(U\)\s*(?:Mission|Execution)\."
    + r")"
)

_ANALYSIS_PROMPTS = [
    "Effects on the enemy",
    "Effects on friendly forces",
    "Deductions - what this means for the plan, and how it is actioned",
]


def _capture(pages: Dict[int, str], start_pattern: str) -> Optional[tuple]:
    """Capture a block up to the next boundary. See agents/_extraction."""
    return _shared_capture(pages, start_pattern, _BOUNDARY)




def _framework_section(heading: str, body: str, page: int) -> OPORDSection:
    return OPORDSection(
        paragraph=Paragraph.SITUATION,
        heading=heading,
        body=body,
        tier=Tier.CONFIRMED,
        citations=[cite(page)],
        prompts=list(_ANALYSIS_PROMPTS),
    )


def _missing_aspect(heading: str) -> OPORDSection:
    """An aspect the order never states still appears, because the grade
    sheet marks all five. A silent omission would read as 'nothing to
    say' rather than 'the order did not state this'."""
    return OPORDSection(
        paragraph=Paragraph.SITUATION,
        heading=heading,
        tier=Tier.COMMANDER_INPUT,
        prompts=["Description (the BN order does not state this)"] + _ANALYSIS_PROMPTS,
        warnings=[f"The battalion order states no '{heading}'. Confirm from the map or Annex B."],
    )


def _weather(pages: Dict[int, str]) -> Optional[OPORDSection]:
    captured = _capture(pages, r"Weather\s+Data")
    rows: List[str] = []
    page = None
    if captured:
        body, page = captured
        for line in body.splitlines():
            if re.match(r"\s*(Date|D[-+]\d|DDay|D\s*Day)\b", line.strip(), re.IGNORECASE):
                rows.append(line.strip())

    prose = _capture(pages, r"\(\d+\)\s*\(U\)\s*Weather\.")
    parts = []
    if prose:
        parts.append(prose[0])
        page = page or prose[1]
    if rows:
        parts.append("\n".join(rows))
    if not parts:
        return None

    return OPORDSection(
        paragraph=Paragraph.SITUATION,
        heading="Weather Analysis (VWPCT-H)",
        body="\n\n".join(parts),
        tier=Tier.CONFIRMED,
        citations=[cite(page or min(pages))],
        prompts=[
            "Effects of visibility on the operation (BMNT, SR, SS, EENT, MR)",
            "Effects of wind, precipitation, cloud cover, temperature and humidity",
            "Effects on the enemy",
            "Effects on friendly forces",
            "Deductions - what this means for the plan",
        ],
    )


def _area_of_influence(task_org_units: Optional[Sequence[str]]) -> OPORDSection:
    """Capability-based, so it comes from Task Organization rather than
    from the order's text."""
    if task_org_units:
        listed = "\n".join(f"- {u}" for u in task_org_units)
        return OPORDSection(
            paragraph=Paragraph.SITUATION,
            heading="Area of Influence",
            body=(
                "The area the company can affect with its own and attached capabilities:\n\n"
                + listed
            ),
            tier=Tier.RECOMMENDED,
            prompts=["Confirm each system's range against the AO and state the resulting area"],
        )
    return OPORDSection(
        paragraph=Paragraph.SITUATION,
        heading="Area of Influence",
        tier=Tier.COMMANDER_INPUT,
        prompts=["State the area the company can affect, by capability and range"],
        warnings=[
            "Area of Influence is capability-based and derives from the Task Organization, "
            "which was not supplied. Run Task Organization first rather than estimating a radius."
        ],
    )


def generate(
    pages: Dict[int, str],
    task_org_units: Optional[Sequence[str]] = None,
) -> List[OPORDSection]:
    """Build Para 1 from the battalion order's own text."""
    sections: List[OPORDSection] = []

    for heading, pattern in (
        ("Area of Interest", r"^\s*a\.\s*\(U\)\s*Area\s+of\s+Interest\."),
        ("Area of Operations", r"^\s*b\.\s*\(U\)\s*Area\s+of\s+Operations\."),
    ):
        got = _capture(pages, pattern)
        if got:
            body, page = got
            sections.append(
                OPORDSection(
                    paragraph=Paragraph.SITUATION, heading=heading, body=body,
                    tier=Tier.CONFIRMED, citations=[cite(page)],
                )
            )

    sections.append(_area_of_influence(task_org_units))

    for aspect in OAKOC_ASPECTS:
        got = _capture(pages, _OAKOC_PATTERNS[aspect])
        if got and got[0].strip():
            sections.append(_framework_section(f"Terrain - {aspect}", got[0], got[1]))
        else:
            sections.append(_missing_aspect(f"Terrain - {aspect}"))

    weather = _weather(pages)
    if weather:
        sections.append(weather)

    # Blocks 11 and 6 of the grade sheet. Higher mission and intent are
    # stated at two echelons, and the sheet marks them together.
    for heading, pattern in (
        ("Friendly Forces - Higher Headquarters, Two Levels Up",
         r"\(1\)\s*\(U\)\s*Higher\s+Headquarters\.\s*Two\s+Levels?\s+Up\."),
        ("Friendly Forces - Higher Headquarters, One Level Up",
         r"\(2\)\s*\(U\)\s*Higher\s+Headquarters\.\s*One\s+Level\s+Up\."),
    ):
        got = _capture(pages, pattern)
        if got and got[0].strip():
            sections.append(
                OPORDSection(
                    paragraph=Paragraph.SITUATION, heading=heading, body=got[0],
                    tier=Tier.CONFIRMED, citations=[cite(got[1])],
                )
            )

    civil = _capture(pages, r"^\s*f\.\s*\(U\)\s*Civil\s+Considerations\.")
    if civil and civil[0].strip():
        body, page = civil
        warnings = []
        # Orders routinely answer this paragraph with a pointer to an
        # annex. A pointer is not the analysis the sheet marks, so say so
        # rather than letting a one-line cross-reference look complete.
        if re.search(r"refer to|see (tab|annex|appendix)", body, re.IGNORECASE) and len(body) < 400:
            warnings.append(
                "The battalion order answers Civil Considerations with a cross-reference. "
                "The ASCOPE / SWEAT-MSO detail lives in the referenced annex and must be "
                "pulled from there before this block is complete."
            )
        citations = [cite(page)]
        body, annex_pages, ref = _resolved_body(body, pages, page)
        if annex_pages:
            citations += [cite(n) for n in annex_pages]
            warnings = [w for w in warnings if "cross-reference" not in w.lower()]
            warnings.append(f"Followed the cross-reference to {ref}. Content below the divider "
                            f"is from that annex, cited to its own pages.")
        sections.append(
            OPORDSection(
                paragraph=Paragraph.SITUATION,
                heading="Civil Analysis (ASCOPE / SWEAT-MSO)",
                body=body, tier=Tier.CONFIRMED, citations=citations,
                prompts=list(_ANALYSIS_PROMPTS), warnings=warnings,
            )
        )

    for heading, pattern in (
        ("Enemy Forces - General Enemy Situation", r"^\s*General\s+Enemy\s+Situation\."),
        ("Enemy Disposition (2 Levels Up)", r"\(U\)\s*ENY\s+Disposition\s*\(2\s*Levels?\s*Up\)\."),
        ("Enemy Disposition (1 Level Up)", r"\(U\)\s*ENY\s+Disposition\s*\(1\s*Level\s*Up\)\."),
    ):
        got = _capture(pages, pattern)
        if got and got[0].strip():
            sections.append(
                OPORDSection(
                    paragraph=Paragraph.SITUATION, heading=heading, body=got[0],
                    tier=Tier.CONFIRMED, citations=[cite(got[1])],
                )
            )

    return sections
