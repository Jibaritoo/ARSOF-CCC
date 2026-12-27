"""Slice 4 -- Blue Plan (agent 4): Paragraphs 2 through 5.

Consolidates four paragraphs into one agent per ADR-006: once the COA is
chosen, the mission statement, the scheme of maneuver, the sustainment
plan and the command relationships are all expressions of the same
decision, worked out together rather than sequentially.

Covers grade sheet blocks 12 (Mission Statement, 3), 13 (Commander's
Intent, 6), 14 (COA Statement, Data 5 + Sketch 2), 15 (Scheme of
Movement and Maneuver, 17), 16 (Sustainment, 3) and 17 (Command and
Control, 3).

THE MOST USEFUL THING THIS AGENT DOES is pull the battalion's specific
task to THIS company out of "Tasks to Subordinate Units". That list is
the company's mission -- a commander takes their task and purpose from
higher and writes a mission statement from it. The real order gives
A/4-23 ten numbered tasks, from "2nd in Order of Movement behind BN
Scouts" to "Seize OBJ BEARS". Extracting those turns a 54-page document
into the half page that is actually addressed to you.

WHAT IT WILL NOT WRITE, and why. The company's own mission statement,
commander's intent, COA statement and scheme of maneuver are
COMMANDER_INPUT. The scheme of maneuver alone is 17 points, more than
any other block on the sheet, and these four are the judgment the
schoolhouse certifies. Generating them would not be a 99% draft; it
would be the tool sitting the exam. Each arrives as the doctrinal
sub-headings a commander fills, with the battalion's own task, intent
and concept extracted alongside as the material to reason from.
"""

from __future__ import annotations

import re
from typing import Dict, List, Optional

from ..models import OPORDSection, Paragraph, Tier
from ._extraction import _resolved_body, capture as _capture_block, cite
from . import proposals

# Three boundaries, because a paragraph, a lettered sub-section and the
# commander's intent all end at different things.
#
# A top-level paragraph contains its own lettered sub-paragraphs, so
# stopping at the first one leaves it empty -- Paragraph 5 ended at
# "a. (U) Command." and produced nothing. And the commander's intent IS
# its expanded purpose, key tasks and end state, so boundarying on those
# dropped the whole section.
_NUMBERED = (
    r"^\s*\d\.\s*\(U\)\s*(?:Situation|Mission|Execution|Sustainment|Command\s+and\s+Signal)\."
    r"|^\s*ACKNOWLEDGE:"
)
_LETTERED = r"^\s*[a-z]\.\s*\(U\)\s*[A-Z]"

_PARA_BOUNDARY = rf"(?:{_NUMBERED})"
_SUB_BOUNDARY = (
    rf"(?:{_NUMBERED}|{_LETTERED}"
    r"|^\s*\(U\)\s*(?:BN\s+Concept|Phasing|Commander)"
    r"|^\s*\(\d+\)\s*\(U\)\s*[A-Z]"
    r")"
)
_INTENT_BOUNDARY = rf"(?:{_NUMBERED}|{_LETTERED}|^\s*\(U\)\s*(?:BN\s+Concept|Phasing))"
_BOUNDARY = _SUB_BOUNDARY

_CROSS_REF = re.compile(r"refer to|see (annex|tab|appendix)", re.IGNORECASE)


def _capture(pages: Dict[int, str], pattern: str, boundary: str = _SUB_BOUNDARY):
    return _capture_block(pages, pattern, boundary)


def _extracted(
    heading: str,
    paragraph: Paragraph,
    got,
    prompts: Optional[List[str]] = None,
    pages: Optional[Dict[int, str]] = None,
) -> Optional[OPORDSection]:
    if not got or not got[0].strip():
        return None
    body, page = got
    citations = [cite(page)]
    warnings = []
    if pages:
        body, annex_pages, ref = _resolved_body(body, pages, page)
        if annex_pages:
            citations += [cite(n) for n in annex_pages]
            warnings.append(f"Followed the cross-reference to {ref}. Content below the divider "
                            f"is from that annex and is cited to its own pages, not to this "
                            f"paragraph.")
    # Orders answer whole paragraphs with a pointer to an annex. A
    # pointer is not the plan, and letting a one-liner look complete is
    # how a student arrives at the brief with an empty Paragraph 4.
    if _CROSS_REF.search(body) and len(body) < 400:
        warnings.append(
            "The battalion order answers this with a cross-reference to an annex rather than "
            "content. Pull the detail from the referenced annex before this block is complete."
        )
    return OPORDSection(
        paragraph=paragraph, heading=heading, body=body,
        tier=Tier.CONFIRMED, citations=citations,
        prompts=prompts or [], warnings=warnings,
    )


def _company_tasks(pages: Dict[int, str], company_name: str):
    """The battalion's specific task list for this company.

    Company headings inside Tasks to Subordinate Units look like
    "(U) A/4-23 IN (S) (ME)", so the designation is matched as a prefix
    and the block runs to the next company heading.
    """
    designation = re.escape(company_name.strip())
    pattern = rf"\(U\)\s*{designation}\b[^\n]*\n"
    boundary = r"(?:^\s*\(U\)\s*[A-Z0-9][^\n]*\(?(?:ME|SE\d|Sustaining Effort)\)?\s*$|^\s*[a-z]\.\s*\(U\)\s*[A-Z])"
    # The last company listed has no next heading, so the next paragraph ends it.
    return _capture_block(pages, pattern, rf"(?:{boundary}|{_NUMBERED})")


def addressed_companies(pages: Dict[int, str]) -> List[str]:
    """Companies the order tasks directly, in the order it lists them.

    Read from the role-marked headings under Tasks to Subordinate Units.
    Platoon-level headings such as "2/C/1-23" are not companies, and
    neither is a battalion-level element such as "BN Scouts".
    """
    joined = "\n".join(pages[n] for n in sorted(pages))
    start = re.search(r"Tasks to Subordinate Units", joined, re.IGNORECASE)
    if not start:
        return []
    found = re.findall(
        r"^\s*\(U\)\s*([A-Z]{1,4}/\d+-\d+|HHC|FSC)\b[^\n]*\((?:ME|SE\d|Sustaining Effort)\)\s*$",
        joined[start.end():], re.MULTILINE,
    )
    return list(dict.fromkeys(found))


def _role_of(pages: Dict[int, str], company_name: str) -> Optional[str]:
    """The company's role marker from Tasks to Subordinate Units, e.g.
    "(U) A/4-23 IN (S) (ME)" -> "ME"."""
    joined = "\n".join(pages[n] for n in sorted(pages))
    line = re.search(rf"\(U\)\s*{re.escape(company_name)}\b[^\n]*", joined)
    if not line:
        return None
    marker = re.search(r"\((ME|SE\d|Sustaining Effort)\)", line.group(0), re.IGNORECASE)
    return marker.group(1).upper() if marker else None


def _proposal(heading: str, paragraph: Paragraph, derivation, prompts: List[str],
              extra_warnings: Optional[List[str]] = None) -> OPORDSection:
    """A drafted section: RECOMMENDED tier, carrying its derivation and
    keeping its review checklist beside the draft."""
    warnings = ["PROPOSAL - the system's own reasoned judgment, to accept, modify or reject. "
                "Nothing here is confirmed fact."]
    if derivation.sources:
        warnings.append("Derived from: " + "; ".join(derivation.sources))
    warnings.extend(derivation.gaps)
    warnings.extend(extra_warnings or [])
    return OPORDSection(
        paragraph=paragraph, heading=heading, body=derivation.text,
        tier=Tier.RECOMMENDED, prompts=prompts, warnings=warnings,
    )


def generate(
    pages: Dict[int, str],
    company_name: str,
) -> List[OPORDSection]:
    """Build Paragraphs 2-5 for the requesting company."""
    sections: List[OPORDSection] = []

    # --- Paragraph 2: Mission ----------------------------------------
    bn_mission = _extracted(
        "Battalion Mission (higher task and purpose)", Paragraph.MISSION,
        _capture(pages, r"^\s*2\.\s*\(U\)\s*Mission\.", _PARA_BOUNDARY),
    )
    if bn_mission:
        sections.append(bn_mission)

    tasks = _company_tasks(pages, company_name)
    tasks_body = tasks[0] if tasks else ""
    role = _role_of(pages, company_name)
    # Objective grids live in the Area of Operations paragraph, not in
    # the task list, so they are looked up across the whole order.
    grids = proposals.control_measure_grids("\n".join(pages[n] for n in sorted(pages)))
    bn_mission_body = bn_mission.body if bn_mission else ""

    if tasks and tasks[0].strip():
        sections.append(
            OPORDSection(
                paragraph=Paragraph.MISSION,
                heading=f"Battalion's Tasks to {company_name}",
                body=tasks[0], tier=Tier.CONFIRMED, citations=[cite(tasks[1])],
                prompts=["Identify which of these is the essential task -- the one that, "
                         "if not done, means mission failure"],
            )
        )
    else:
        sections.append(
            OPORDSection(
                paragraph=Paragraph.MISSION,
                heading=f"Battalion's Tasks to {company_name}",
                tier=Tier.COMMANDER_INPUT,
                prompts=["List the tasks the battalion assigned this company"],
                warnings=[
                    f"No task list for '{company_name}' was found under the battalion order's "
                    "Tasks to Subordinate Units. Check the company designation, or confirm the "
                    "order addresses this company at all."
                ],
            )
        )

    sections.append(_proposal(
        "Company Mission Statement", Paragraph.MISSION,
        proposals.mission_statement(company_name, tasks_body, bn_mission_body, role,
                                    grids=grids),
        prompts=[
            "Is the essential task the right one, in doctrinal task language?",
            "Is the time correct for this company, or does it differ from the battalion's?",
            "Does the purpose read as YOUR why, not a copy of the battalion's?",
            "One sentence. No fluff, no hedging.",
        ],
        extra_warnings=["This is the single most important sentence in the order."],
    ))

    # --- Paragraph 3: Execution --------------------------------------
    intent = _extracted(
        "Battalion Commander's Intent", Paragraph.EXECUTION,
        _capture(pages, r"^\s*\(U\)\s*Commander.s\s+Intent\.", _INTENT_BOUNDARY),
    )
    if intent:
        sections.append(intent)

    for heading, pattern in (
        ("Battalion Concept of Operations", r"^\s*\(U\)\s*BN\s+Concept\."),
        ("Battalion Scheme of Maneuver", r"^\s*b\.\s*\(U\)\s*Scheme\s+of\s+Maneuver\."),
        ("Battalion Scheme of Fires", r"^\s*[a-z]\.\s*\(U\)\s*Scheme\s+of\s+Fires\."),
        ("Battalion Scheme of Information Collection",
         r"^\s*[a-z]\.\s*\(U\)\s*Scheme\s+of\s+Information\s+Collection\."),
        ("Coordinating Instructions", r"^\s*[a-z]\.\s*\(U\)\s*Coordinating\s+Instructions\."),
    ):
        s = _extracted(heading, Paragraph.EXECUTION, _capture(pages, pattern), pages=pages)
        if s:
            sections.append(s)

    bn_intent_body = next(
        (x.body for x in sections if x.heading == "Battalion Commander's Intent"), "")
    sections.append(_proposal(
        "Company Commander's Intent", Paragraph.EXECUTION,
        proposals.commanders_intent(tasks_body, bn_intent_body, bn_mission_body),
        prompts=[
            "Is the expanded purpose YOURS, or still the battalion's restated?",
            "Do the key tasks hold regardless of how the plan unfolds?",
            "Does the end state cover friendly, enemy, terrain and civil?",
        ],
    ))

    sections.append(_proposal(
        "Course of Action Statement", Paragraph.EXECUTION,
        proposals.coa_statement(tasks_body, bn_mission_body, role),
        prompts=[
            "Form of maneuver or defensive technique",
            "Is the proposed decisive point right, and why is it decisive?",
            "Main effort and supporting efforts, each with task and purpose",
            "Purpose of fires, and the risk you accept",
        ],
        extra_warnings=["Block 14 is marked on both the statement and its sketch -- the FF COA "
                        "Sketch is one of the seven required graphics (-10 points if missing)."],
    ))

    sections.append(_proposal(
        "Scheme of Movement and Maneuver", Paragraph.EXECUTION,
        proposals.scheme_of_maneuver(tasks_body, role),
        prompts=[
            "Is the phasing right, and does each phase have a purpose?",
            "Assign each subordinate element its task and purpose",
            "Actions on the objective",
            "SOSRA for each obstacle -- suppress, obscure, secure, reduce, assault",
            "Branches and sequels, tied to the threat decision points",
        ],
        extra_warnings=["17 points -- the heaviest block on the grade sheet. The FF SOM and "
                        "SOSRA sketches are both required graphics (-10 points each)."],
    ))

    # --- Paragraph 4: Sustainment -------------------------------------
    s = _extracted(
        "Sustainment", Paragraph.SUSTAINMENT,
        _capture(pages, r"^\s*4\.\s*\(U\)\s*Sustainment\.", _PARA_BOUNDARY),
        pages=pages,
        prompts=[
            "Classes of supply and resupply triggers",
            "Casualty collection points and medical evacuation",
            "Maintenance and recovery",
            "Personnel services, including EPW handling",
        ],
    )
    sections.append(s or OPORDSection(
        paragraph=Paragraph.SUSTAINMENT, heading="Sustainment",
        tier=Tier.COMMANDER_INPUT,
        prompts=["Supply", "Casualty evacuation", "Maintenance", "Personnel"],
        warnings=["The battalion order states no Paragraph 4 that could be found."],
    ))

    # --- Paragraph 5: Command and Signal ------------------------------
    s = _extracted(
        "Command and Signal", Paragraph.COMMAND_AND_SIGNAL,
        _capture(pages, r"^\s*5\.\s*\(U\)\s*Command\s+and\s+Signal\.", _PARA_BOUNDARY),
        pages=pages,
        prompts=[
            "Location of the commander and key leaders by phase",
            "Succession of command",
            "PACE plan -- primary, alternate, contingency, emergency",
            "Challenge and password, running password, number combination",
        ],
    )
    sections.append(s or OPORDSection(
        paragraph=Paragraph.COMMAND_AND_SIGNAL, heading="Command and Signal",
        tier=Tier.COMMANDER_INPUT,
        prompts=["Command locations", "Succession of command", "PACE plan"],
        warnings=["The battalion order states no Paragraph 5 that could be found."],
    ))

    return sections
