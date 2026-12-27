"""
"Common knowledge" typical capabilities by unit type (Slice 1H).

This is deliberately NOT the same kind of source as
doctrine/unit_templates.py. The org-chart templates are built from
specific, cited ATP paragraphs. This module is general Army knowledge
about what a unit of a given TYPE usually brings -- e.g. an attached
engineer squad typically brings breaching/demolition equipment, even
if the BN order never says so explicitly.

CRITICAL RULE: this is advisory only. Results here go into
`Unit.typical_capabilities`, never into `Unit.capabilities` (which
stays strictly limited to what the BN order actually states -- see
ingestion/extractor.py). Every caller and every rendering must keep
these two lists visibly separate and label typical capabilities as
unconfirmed. The whole point of this module is to give a commander
useful situational awareness without letting a guess masquerade as a
confirmed fact.

Matching is a coarse, first-match keyword lookup against the unit's
name -- meant to prompt "you may want to verify this," not to serve
as an authoritative capability roster. A unit with no keyword match
gets an empty list; that's a correct result, not a gap to fill.
"""

from __future__ import annotations

import re
from typing import List, Tuple

# Order matters: more specific patterns should be listed before
# broader ones that could also match the same text, since this is a
# first-match lookup rather than an accumulate-all-matches one.
#
# Every branch needs BOTH its spelled-out name and its standard Army
# abbreviation -- real orders overwhelmingly use the abbreviation
# ("12 EN Squad 1/A", "CA Team 251"). Missing one is silent: the unit
# just gets no suggestion. That defect has now recurred three times
# (AR, EN, CA). Abbreviations must be \b-anchored so they can't fire
# on a substring of an unrelated word ("EN" vs. "Enabler").
_TYPICAL_CAPABILITIES: List[Tuple[str, List[str]]] = [
    (r"\bmiclic\b", ["Mine Clearing Line Charge (MICLIC)"]),
    (
        r"combat engineer|\bengineer\b|\ben\b",
        ["Breaching/demolition equipment", "Route/obstacle clearance capability (e.g. MICLIC, ACE, if equipped)"],
    ),
    (r"\bsniper\b", ["Precision long-range rifle system"]),
    (r"\bcav\b|cavalry", ["Reconnaissance/security capability (organic scout or cavalry assets)"]),
    (
        r"\bscout\b|reconnaissance|\brecon\b",
        ["Enhanced observation/optics", "Possible organic UAS (unit-dependent)"],
    ),
    (r"\bmortar\b", ["Mortar system (echelon-dependent: 60mm/81mm/120mm)"]),
    (r"field artillery|\bfa\b", ["Cannon/howitzer system"]),
    (r"air defense|\badam\b", ["Man-portable or vehicle-mounted air defense system"]),
    (r"\bmedical\b|\bmedic\b", ["Casualty treatment/evacuation capability"]),
    (r"military police|\bmp\b", ["Detainee operations / route security capability"]),
    (r"\bsignal\b", ["Extended communications / retransmission capability"]),
    (r"\buas\b|\bdrone\b", ["Unmanned aerial reconnaissance capability"]),
    (r"\beod\b|explosive ordnance", ["Explosive ordnance disposal capability"]),
    (r"civil affairs|\bca\b", ["Civil-military liaison capability"]),
    (r"\bpsyop\b", ["Information/influence operations capability"]),
    (r"military working dog|\bk9\b", ["Explosive/narcotics detection capability"]),
    (
        r"\barmor\b|\btank\b|\bar\b",
        [
            "Tank/armored vehicle firepower and protection -- generic keyword guess only. "
            "If the attached unit's own company_type is armor_company or "
            "mechanized_infantry_company, its real doctrine template (Slice 1G) supersedes "
            "this typical-capability guess with a cited platform and per-company vehicle count."
        ],
    ),
]


def suggest_typical_capabilities(unit_name: str) -> List[str]:
    """Return "common knowledge" capabilities suggested by a unit's
    name/type keyword. Empty list if nothing matches -- never a forced
    guess. Advisory only; callers must render this clearly separate
    from confirmed capabilities.
    """
    for pattern, capabilities in _TYPICAL_CAPABILITIES:
        if re.search(pattern, unit_name, re.IGNORECASE):
            return list(capabilities)
    return []
