"""Slice 3 -- Threat Assessment (agent 3).

Covers grade sheet blocks 8 (Determine Threat COA, Data 5 + Sketch 2),
9 (Enemy Concept of Operations, 2) and 10 (Situation Template, 8), and
deepens block 7 (Evaluate the Threat).

WHAT THIS AGENT DRAWS ON, per the SME: the General Situation, the
threat's own doctrinal template -- how that enemy fights according to
doctrine -- and the terrain, which constrains what the enemy can
actually do.

THE DOCTRINE SUBSTITUTION RULE, and why it is made visible:

    "If we do not have doctrine for the enemy, then we use our own
    doctrine to determine."

Friendly doctrine encodes what is tactically sound given terrain and
capability, so in the absence of the enemy's own it is the best
available model of competent behaviour. But a course of action derived
that way is NOT a confirmed fact about the enemy. It is a reasoned
substitution, and the student inherits its assumption. So every section
produced on a substituted template says so in its own text -- a student
should never discover late that the threat template they briefed came
from US doctrine rather than the enemy's.

WHAT THE BATTALION ORDER DOES AND DOES NOT GIVE: verified against the
Tomahawk Strike order. It states enemy composition, capabilities by
warfighting function, the most probable course of action and the enemy
concept. It states NO most-dangerous course of action, NO high-value or
high-payoff target list, and NO situation template -- the three heaviest
analytical products on the sheet. Those are developed, not extracted.
"""

from __future__ import annotations

from typing import Dict, List, Optional

from ..models import OPORDSection, Paragraph, Tier
from ._extraction import capture as _capture_block, cite
from . import proposals

# The six warfighting functions (ADP 3-0). The sheet expects the threat
# analysed across them; an order typically states only some.
WARFIGHTING_FUNCTIONS: List[str] = [
    "Command and Control",
    "Movement and Maneuver",
    "Intelligence",
    "Fires",
    "Sustainment",
    "Protection",
]

_WFF_PATTERNS: Dict[str, str] = {
    "Command and Control": r"\(\d+\)\s*\(?U?\)?\s*Command\s+and\s+Control\b",
    "Movement and Maneuver": r"\(\d+\)\s*\(?U?\)?\s*Movement\s+and\s+Man(?:e|oe)uver\b",
    "Intelligence": r"\(\d+\)\s*\(?U?\)?\s*Intelligence\b",
    "Fires": r"\(\d+\)\s*\(?U?\)?\s*Fires\b",
    "Sustainment": r"\(\d+\)\s*\(?U?\)?\s*Sustainment\b",
    "Protection": r"\(\d+\)\s*\(?U?\)?\s*Protection\b",
}

_BOUNDARY = (
    r"(?:"
    + "|".join(_WFF_PATTERNS.values())
    + r"|^\s*\(\d+\)\s*\(?U?\)?\s*Enemy\s+Most\s+Probable"
    + r"|^\s*[a-z]\.\s*\(U\)"
    + r"|^\s*\d\.\s*\(U\)\s*(?:Mission|Execution)\."
    + r"|^\s*\(U\)\s*Composition\."
    + r"|^\s*\(U\)\s*Capabilities\s+by\s+Warfighting"
    + r")"
)

_SUBSTITUTION_NOTE = (
    "No doctrinal template for this threat was supplied, so friendly (US Army) doctrine is "
    "the basis for what competent enemy behaviour looks like here. This is a reasoned "
    "substitution, not a confirmed fact about the enemy -- verify it against any available "
    "threat doctrine before briefing."
)


def _capture(pages: Dict[int, str], pattern: str):
    return _capture_block(pages, pattern, _BOUNDARY)


def _proposed(heading: str, derivation, prompts, threat_doctrine_available: bool,
              extra_warnings=None) -> OPORDSection:
    """A drafted threat product: RECOMMENDED, carrying its derivation."""
    warnings = ["PROPOSAL - the system's own reasoned judgment, to accept, modify or reject. "
                "The battalion order does not state this."]
    if derivation.sources:
        warnings.append("Derived from: " + "; ".join(derivation.sources))
    warnings.extend(derivation.gaps)
    if not threat_doctrine_available:
        warnings.append(_SUBSTITUTION_NOTE)
    warnings.extend(extra_warnings or [])
    return OPORDSection(
        paragraph=Paragraph.SITUATION, heading=heading, body=derivation.text,
        tier=Tier.RECOMMENDED, prompts=list(prompts), warnings=warnings,
    )


def _developed(
    heading: str,
    prompts: List[str],
    threat_doctrine_available: bool,
    extra_warning: Optional[str] = None,
) -> OPORDSection:
    """A product the battalion order does not state, which the student
    develops from the threat template, the terrain and the situation."""
    warnings = ["The battalion order does not state this. It is developed, not extracted."]
    if not threat_doctrine_available:
        warnings.append(_SUBSTITUTION_NOTE)
    if extra_warning:
        warnings.append(extra_warning)
    return OPORDSection(
        paragraph=Paragraph.SITUATION,
        heading=heading,
        tier=Tier.COMMANDER_INPUT,
        prompts=prompts,
        warnings=warnings,
    )


def generate(
    pages: Dict[int, str],
    threat_doctrine_available: bool = False,
) -> List[OPORDSection]:
    """Build the threat assessment sections of Para 1."""
    sections: List[OPORDSection] = []
    whole = chr(10).join(pages[n] for n in sorted(pages))

    # --- extracted from the order -------------------------------------
    got = _capture(pages, r"^\s*\(U\)\s*Composition\.")
    composition_text = got[0] if got else ""
    if got and got[0].strip():
        sections.append(
            OPORDSection(
                paragraph=Paragraph.SITUATION,
                heading="Threat Composition and Strength",
                body=got[0], tier=Tier.CONFIRMED, citations=[cite(got[1])],
                prompts=["Confirm weapon ranges against the AO", "Identify the threat's decisive capability"],
            )
        )

    enemy_capability_text = [composition_text]
    for wff in WARFIGHTING_FUNCTIONS:
        got = _capture(pages, _WFF_PATTERNS[wff])
        if got and got[0].strip():
            enemy_capability_text.append(got[0])
            sections.append(
                OPORDSection(
                    paragraph=Paragraph.SITUATION,
                    heading=f"Threat Warfighting Function - {wff}",
                    body=got[0], tier=Tier.CONFIRMED, citations=[cite(got[1])],
                    prompts=["Effects on friendly forces", "Deductions - how the plan accounts for this"],
                )
            )
        else:
            sections.append(_proposed(
                f"Threat Warfighting Function - {wff}",
                proposals.threat_warfighting_function(wff, whole),
                [f"Confirm threat {wff} against the threat template",
                 "Effects on friendly forces",
                 "Deductions - how the plan accounts for this"],
                threat_doctrine_available,
                extra_warnings=[f"The order does not label threat {wff}; this is proposed from "
                                "what it states about the enemy elsewhere."],
            ))

    # Doctrinally this is the most LIKELY course of action; orders write
    # it either way, so both spellings resolve to the same section.
    mlcoa = _capture(
        pages,
        r"\(\d+\)\s*\(?U?\)?\s*Enemy\s+Most\s+(?:Probable|Likely)\s+Course\s+of\s+Action\.",
    )
    mlcoa_text = mlcoa[0] if mlcoa else ""
    if mlcoa and mlcoa[0].strip():
        body, page = mlcoa
        sections.append(
            OPORDSection(
                paragraph=Paragraph.SITUATION,
                heading="Threat Most Likely Course of Action (MLCOA)",
                body=body, tier=Tier.CONFIRMED, citations=[cite(page)],
                prompts=[
                    "Confirm this COA remains valid against current terrain and disposition",
                    "State the enemy's decisive point and the risk they accept in choosing this COA",
                ],
            )
        )
        # Block 9 is marked separately from block 8, so the enemy's
        # purpose and decisive point get their own section rather than
        # being left buried inside the COA narrative.
        sections.append(
            OPORDSection(
                paragraph=Paragraph.SITUATION,
                heading="Enemy Concept of Operations",
                body=body, tier=Tier.CONFIRMED, citations=[cite(page)],
                prompts=[
                    "State the enemy's purpose in one sentence",
                    "State the enemy's decisive point and why it is decisive",
                    "State the enemy main effort and supporting efforts, with their purposes",
                ],
            )
        )

    # --- developed, because the order does not state them --------------
    # Listing a dangerous enemy action is not the product; the reasoning
    # around it is. An MDCOA that stops at "the enemy could do X and it
    # would be bad" gives a commander nothing to act on. The trigger and
    # the indicators are what connect this analysis to friendly
    # decisions -- a trigger tells the commander what NOT to do, and an
    # indicator tells the collection plan what to watch for.
    sections.append(_proposed(
        "Threat Most Dangerous Course of Action (MDCOA)",
        proposals.mdcoa(mlcoa_text, whole, composition_text),
        [
            "WHY would the enemy do it? State the motive.",
            "What makes it dangerous to FRIENDLY forces?",
            "What makes it dangerous to the ENEMY themselves?",
            "Why would the enemy NOT do it? Name the risk they accept.",
            "What TRIGGERS it, so the plan can avoid setting it off?",
            "How would we IDENTIFY it - what change in composition and disposition?",
            "Which decision point does this drive, and what does the plan branch to?",
        ],
        threat_doctrine_available,
    ))

    sections.append(_proposed(
        "High-Value Target List (HVTL)",
        proposals.hvtl(chr(10).join(enemy_capability_text), mlcoa_text),
        ["Rank by the effect losing each would have on the enemy COA",
         "Add anything the threat template names that the order does not"],
        threat_doctrine_available,
    ))

    sections.append(_developed(
        "High-Payoff Target List (HPTL)",
        [
            "Which high-value targets, if attacked, most benefit OUR plan",
            "Who detects, who delivers, who assesses for each",
        ],
        threat_doctrine_available,
        extra_warning="HPTL derives from the HVTL and from the friendly scheme of maneuver, "
                      "so it cannot be finalised before the Blue Plan is.",
    ))

    sections.append(_developed(
        "Situation Template (SITTEMP)",
        [
            "Enemy positions and weapon ranges laid over the terrain",
            "Enemy decisive point and engagement areas",
            "Expected timing of enemy actions",
        ],
        threat_doctrine_available,
        extra_warning="SITTEMP is one of the seven required graphics (-10 points if missing) "
                      "and is the single heaviest block on the sheet at 8 points.",
    ))

    return sections
