"""
Slices 1A / 1B / 1C / 1D / 1E / 1H -- read and dissect the BN order.

This is a placeholder heuristic extractor (regex/keyword based) so the
full pipeline runs end-to-end today. Replace `extract_bn_order` with an
LLM-backed extraction call when ready -- keep the return type (BNOrder)
identical so nothing downstream (analysis, generation) needs to change.
"""

from __future__ import annotations

import re
from typing import List, Optional

from ..models import BNOrder, GraphicControlMeasure, Unit, UnitRelationship

# Matches a line like:
#   - 1st Platoon, D/1-23 AR: OPCON to A/1-23 IN, NLT 220600ZAUG26
# capturing the unit name, the relationship verb (ATT/OPCON/TACON/
# ADCON/DET/DS/GS/HAB), and the company it's tasked to/from. A trailing
# capability note (e.g. "(MICLIC)") is parsed separately, since it can
# follow either the company or an effective-time clause.
_UNIT_ATTRIBUTION_RE = re.compile(
    r"^-\s*(?P<name>[^:]+):\s*"
    r"(?P<verb>ATT|OPCON|TACON|ADCON|DET|DS|GS|HAB(?:ITUAL)?)\s*(?:to|from)\s*"
    r"(?P<company>[A-Za-z0-9/\-]+(?:[ ][A-Za-z0-9/\-]+)*?)(?:\s*,|\s*$|\s*\()",
    re.IGNORECASE,
)

# Trailing "(...)" at the end of the line -- captures major
# capabilities (crew-served weapons and above, vehicles, special
# capabilities) when the BN order states them. Never inferred if
# absent (Slice 1H).
_CAPABILITY_RE = re.compile(r"\(([^)]+)\)\s*$")

_COMMAND_RELATIONSHIP_VERBS = {"ATT": "ATTACHED", "OPCON": "OPCON", "TACON": "TACON", "ADCON": "ADCON"}


def extract_bn_order(raw_text: str) -> BNOrder:
    """Parse raw BN order text into a structured BNOrder.

    TODO(LLM extraction): swap the body of this function for a call
    that prompts an LLM to return JSON matching the BNOrder schema.
    Everything else in the pipeline depends only on the schema, not on
    how it was produced.

    TODO(multi-section ingestion): this currently only reads whatever
    text it's given, on the assumption it's the Task Organization
    paragraph. Real orders sometimes put direct support / general
    support relationships in annexes rather than paragraph 1 -- see
    open design question in specs/SLICE_1F.md before extending this.
    """
    order = BNOrder(raw_text=raw_text)

    order.task_org_line_present = bool(
        re.search(r"task\s*organi[sz]ation", raw_text, re.IGNORECASE)
    )

    order.organic_units = _extract_units(raw_text, "organic", UnitRelationship.ORGANIC)
    order.attached_units = _extract_attributed_block(
        raw_text, "Attached:", UnitRelationship.ATTACHED, capture_command_relationship=True
    )
    # A stated command relationship is captured in every block, not
    # just Attached: if the order says an element is OPCON/TACON/ADCON,
    # that has to reach the produced task org regardless of which
    # heading it sat under (Slice 1B). Support verbs like DS/GS aren't
    # command relationships, so they still leave the field unset.
    order.detached_units = _extract_attributed_block(
        raw_text, "Detached:", UnitRelationship.DETACHED, capture_command_relationship=True
    )
    order.direct_support_assets = _extract_attributed_block(
        raw_text,
        "Direct Support:",
        UnitRelationship.DIRECT_SUPPORT,
        capture_command_relationship=True,
        capture_habitual_flag=True,
    )
    order.general_support_assets = _extract_attributed_block(
        raw_text,
        "General Support:",
        UnitRelationship.GENERAL_SUPPORT,
        capture_command_relationship=True,
        capture_habitual_flag=True,
    )

    order.control_measures = _extract_control_measures(raw_text)

    return order


def _extract_units(raw_text: str, keyword_pattern: str, relationship: UnitRelationship) -> List[Unit]:
    """Simple single-line, comma-separated unit extraction. Used for
    the Organic line, which doesn't carry company attribution."""
    units: List[Unit] = []
    pattern = re.compile(rf"{keyword_pattern}[:\-]\s*(.+)", re.IGNORECASE)
    for match in pattern.finditer(raw_text):
        line = match.group(1).strip()
        for name in re.split(r",|;", line):
            name = name.strip()
            if name:
                units.append(Unit(name=name, relationship=relationship))
    return units


def _extract_capabilities(line: str) -> List[str]:
    """Pull a trailing '(cap1, cap2)' note off the end of a line, if
    present. Returns an empty list if the BN order didn't state one --
    never guessed from the unit's name/type."""
    match = _CAPABILITY_RE.search(line)
    if not match:
        return []
    return [c.strip() for c in match.group(1).split(",") if c.strip()]


def _extract_attributed_block(
    raw_text: str,
    heading: str,
    relationship: UnitRelationship,
    capture_command_relationship: bool = False,
    capture_habitual_flag: bool = False,
) -> List[Unit]:
    """Parse a heading-delimited block of '- <name>: <VERB> to/from
    <company>[, ...][ (capability, ...)]' lines, capturing which
    company each element is tasked to/from in `Unit.parent_unit`,
    (optionally) the command relationship verb in
    `Unit.command_relationship`, (optionally) whether the verb was
    HAB/HABITUAL in `Unit.is_habitual` (a descriptive tag, independent
    of `relationship` -- see Slice 1D), and any trailing capability
    note in `Unit.capabilities`.

    Placeholder-format assumption: each element is listed on its own
    line starting with '- ' under a heading line like 'Attached:'. The
    block ends at the next blank line.
    """
    lines = raw_text.splitlines()
    units: List[Unit] = []
    capturing = False

    for line in lines:
        stripped = line.strip()

        if not capturing:
            if stripped.lower() == heading.lower():
                capturing = True
            continue

        if stripped == "":
            break  # end of this block

        capabilities = _extract_capabilities(stripped)

        match = _UNIT_ATTRIBUTION_RE.match(stripped)
        if match:
            verb = match.group("verb").upper()

            command_relationship = None
            if capture_command_relationship:
                command_relationship = _COMMAND_RELATIONSHIP_VERBS.get(verb)  # None if not a command-relationship verb

            is_habitual = capture_habitual_flag and verb.startswith("HAB")

            units.append(
                Unit(
                    name=match.group("name").strip(),
                    relationship=relationship,
                    parent_unit=match.group("company").strip(),
                    command_relationship=command_relationship,
                    is_habitual=is_habitual,
                    capabilities=capabilities,
                )
            )
        elif stripped.startswith("-"):
            # A list item that didn't match the expected pattern --
            # still capture the name, but leave parent_unit/
            # command_relationship unset so it surfaces as an
            # attribution gap downstream instead of being silently
            # dropped or guessed.
            name = stripped.lstrip("-").split(":")[0].strip()
            if name:
                units.append(Unit(name=name, relationship=relationship, capabilities=capabilities))

    return units


def _extract_control_measures(raw_text: str) -> List[GraphicControlMeasure]:
    """Placeholder control-measure detection (phase lines, boundaries, etc.).

    Matches both spelled-out terms and common doctrine abbreviations
    (PL, OBJ, CP, AA), since real orders use the abbreviations.
    """
    patterns = {
        "Phase Line": r"\bphase line\b|\bPL\b",
        "Boundary": r"\bboundary\b",
        "Objective": r"\bobjective\b|\bOBJ\b",
        "Checkpoint": r"\bcheckpoint\b|\bCP\b",
        "Axis of Advance": r"\baxis of advance\b|\bAA\b",
    }
    measures: List[GraphicControlMeasure] = []
    for name, pattern in patterns.items():
        if re.search(pattern, raw_text, re.IGNORECASE):
            measures.append(GraphicControlMeasure(name=name, present=True))
    return measures
