"""Slice 5 -- Warning Order (agent 5). A distillation, not an author.

Per ADR-003: a real WARNO trades completeness for speed because
subordinates must start moving before the full order exists. This tool
has no such constraint, so it optimises for guaranteed alignment
instead -- every fact here is derived from already-locked Situation,
Threat and Blue Plan output.

That is enforced structurally rather than by discipline: this agent
takes locked OPORDSection objects as input and never reads the
battalion order. It cannot introduce a fact the rest of the draft does
not already contain, which makes a WARNO that contradicts the OPORD
impossible by construction.

IT CANNOT DISTIL WHAT HAS NOT BEEN WRITTEN. Blue Plan leaves the
company mission statement, intent, COA statement and scheme of maneuver
to the commander. Until those are filled there is nothing to summarise
for Tentative Mission or Execution -- and a WARNO that looks issued
while its mission line is quietly blank is the worst available outcome.
So an unfilled source names the section that must be completed first.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Sequence, Tuple

from ..models import OPORDSection, Paragraph, Tier


@dataclass(frozen=True)
class _Item:
    heading: str
    # Only this paragraph is searched. "Threat Warfighting Function -
    # Sustainment" sits in Paragraph 1, and matching on heading alone
    # briefed the enemy's logistics as the company's own.
    paragraph: Paragraph
    # Headings in the locked draft this item distils from, matched as
    # case-insensitive substrings, in priority order.
    sources: Tuple[str, ...]


# The six sub-items the grade sheet lists under block 1.
WARNO_ITEMS: List[_Item] = [
    _Item("Initial Task Organization", Paragraph.SITUATION,
          ("task organization", "attached", "detached", "organic")),
    _Item("General Situation", Paragraph.SITUATION,
          ("enemy forces - general", "area of operations", "terrain - key terrain",
           "most likely course of action")),
    _Item("Tentative Mission", Paragraph.MISSION,
          ("company mission statement", "battalion's tasks to", "battalion mission")),
    _Item("Execution", Paragraph.EXECUTION,
          ("company commander's intent", "scheme of movement and maneuver",
           "course of action statement")),
    _Item("Sustainment", Paragraph.SUSTAINMENT, ("sustainment",)),
    _Item("Command and Signal", Paragraph.COMMAND_AND_SIGNAL, ("command and signal",)),
]

_MAX_CHARS = 600


def _match(sections: Sequence[OPORDSection], needle: str) -> List[OPORDSection]:
    return [s for s in sections if needle in s.heading.lower()]


def _distil(body: str) -> str:
    """A WARNO is a summary. Keep the leading substance, not the whole
    paragraph -- but never paraphrase, since rewording is how a WARNO
    starts to drift from the order it is supposed to mirror."""
    text = " ".join(body.split())
    if len(text) <= _MAX_CHARS:
        return text
    cut = text[:_MAX_CHARS]
    stop = max(cut.rfind(". "), cut.rfind("; "))
    return (cut[: stop + 1] if stop > 200 else cut).strip() + " [...]"


def generate(locked_sections: Sequence[OPORDSection]) -> List[OPORDSection]:
    """Distil a Warning Order from the locked draft."""
    out: List[OPORDSection] = []

    for item in WARNO_ITEMS:
        in_scope = [s for s in locked_sections if s.paragraph is item.paragraph]
        matched: List[OPORDSection] = []
        for needle in item.sources:
            matched = _match(in_scope, needle)
            if matched:
                break

        usable = [s for s in matched if s.body.strip()]
        pending = [s for s in matched if s.tier is Tier.COMMANDER_INPUT]

        if usable:
            body = "\n\n".join(f"{s.heading}: {_distil(s.body)}" for s in usable[:3])
            citations: List[str] = []
            for s in usable[:3]:
                citations.extend(c for c in s.citations if c not in citations)
            warnings = []
            if pending:
                warnings.append(
                    "Partly derived. Still unwritten: "
                    + ", ".join(s.heading for s in pending)
                )
            out.append(OPORDSection(
                paragraph=Paragraph.SITUATION,
                heading=f"WARNO - {item.heading}",
                body=body,
                tier=Tier.CONFIRMED if citations else Tier.RECOMMENDED,
                citations=citations,
                warnings=warnings,
            ))
            continue

        # Nothing to distil. Name the dependency rather than emit a
        # blank line that reads as though the WARNO were issued.
        blockers = [s.heading for s in pending] or list(item.sources[:2])
        out.append(OPORDSection(
            paragraph=Paragraph.SITUATION,
            heading=f"WARNO - {item.heading}",
            tier=Tier.COMMANDER_INPUT,
            prompts=[f"Complete '{b}' first; this line distils from it" for b in blockers],
            warnings=[
                f"Cannot be distilled yet. The WARNO derives every fact from the locked draft "
                f"(ADR-003), and nothing addressing {item.heading} has been written."
            ],
        ))

    return out


def render_markdown(warno: Sequence[OPORDSection], company_name: str) -> str:
    lines = [f"# WARNING ORDER - {company_name}", "",
             "Distilled from the locked order. Introduces no fact the order does not state.", ""]
    for s in warno:
        lines.append(f"## {s.heading.replace('WARNO - ', '')}")
        lines.append("")
        if s.tier is Tier.COMMANDER_INPUT:
            for w in s.warnings:
                lines.append(f"*{w}*")
            for p in s.prompts:
                lines.append(f"- [ ] {p}")
        else:
            lines.append(s.body)
            if s.citations:
                lines.append("")
                lines.append("Sources: " + "; ".join(s.citations))
            for w in s.warnings:
                lines.append(f"> {w}")
        lines.append("")
    return "\n".join(lines)
