"""Slice 0 -- the company OPORD document model.

Every domain agent produces OPORDSection objects and nothing else, so a
new agent plugs in without changing assembly, the rubric check, or any
other agent. Same seam that let Task Organization swap its extractor.

PROVENANCE IS STRUCTURAL, NOT OPTIONAL. A section cannot be constructed
without declaring where its content came from. A CONFIRMED section with
no citation raises rather than being created -- the merge of a cited
fact and a guess is the one failure this project exists to prevent, so
the model refuses to represent it.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List


class Paragraph(Enum):
    """The five paragraphs of an operations order, in order."""

    SITUATION = (1, "Situation")
    MISSION = (2, "Mission")
    EXECUTION = (3, "Execution")
    SUSTAINMENT = (4, "Sustainment")
    COMMAND_AND_SIGNAL = (5, "Command and Signal")

    def __init__(self, number: int, title: str):
        self.number = number
        self.title = title

    @property
    def label(self) -> str:
        return f"{self.number}. {self.title}"


class Tier(Enum):
    """Provenance of a section's content (ADR-005, extended).

    COMMANDER_INPUT is new here and deliberate. A company's scheme of
    maneuver is the student's own judgment and is the thing the
    schoolhouse certifies. Generating one would not be a 99% draft; it
    would be the tool doing the graded work. So the model declines, and
    emits structured prompts instead.
    """

    CONFIRMED = "confirmed"
    TYPICAL = "typical"
    RECOMMENDED = "recommended"
    COMMANDER_INPUT = "commander input required"


@dataclass
class OPORDSection:
    paragraph: Paragraph
    heading: str
    tier: Tier
    body: str = ""
    citations: List[str] = field(default_factory=list)
    # Doctrinal sub-headings a student fills for a COMMANDER_INPUT
    # section, so they supply judgment rather than formatting.
    prompts: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)

    def __post_init__(self):
        if self.tier is Tier.CONFIRMED and not self.citations:
            raise ValueError(
                f"Section '{self.heading}' is CONFIRMED but cites nothing. A confirmed fact "
                "must trace to the BN order or a cited doctrine paragraph."
            )
        if self.tier is Tier.COMMANDER_INPUT and self.body.strip():
            raise ValueError(
                f"Section '{self.heading}' is COMMANDER_INPUT and must not carry generated "
                "content. Supply `prompts` for the student instead."
            )


@dataclass
class CompanyOPORD:
    company_name: str
    sections: List[OPORDSection] = field(default_factory=list)
    # The WARNO is a separate product briefed ahead of the order, but
    # the grade sheet marks it as block 1, so the rubric must see it.
    warno: List[OPORDSection] = field(default_factory=list)
    graphics: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)

    def add(self, section: OPORDSection) -> None:
        self.sections.append(section)

    def by_paragraph(self) -> Dict[Paragraph, List[OPORDSection]]:
        out: Dict[Paragraph, List[OPORDSection]] = {p: [] for p in Paragraph}
        for s in self.sections:
            out[s.paragraph].append(s)
        return out
