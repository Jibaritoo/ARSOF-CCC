"""Slice 1O -- the military symbol construction grammar, from FM 1-02.2.

Source: FM 1-02.2, Military Symbols, 23 January 2025 (INCL C1),
Headquarters Department of the Army. Unclassified, approved for public
release, distribution unlimited.

THE GOVERNING PRINCIPLE: the manual is a rule system, not a catalog.

Per the SME, FM 1-02.2 is "NOT the complete exhausted list ... but
instead should be treated like a mathematical equation where you take
the concepts and limits from the graphics and apply them to the unit and
create one for the unit." The manual agrees in its own words (para
1-20): symbol construction "is a logographic writing system like words
in written language," and a user who finds a gap in the construct
language is told to contact the Army symbologist -- not left without a
symbol.

So a unit whose exact symbol is not illustrated is COMPOSED from the
grammar. It is never reported as nonexistent, and never invented
freehand: composing means applying the manual's stated frames, icons and
amplifier fields, each traceable to its paragraph or table.

WHY THIS FILE HOLDS RULES AND NOT ARTWORK: FM 1-02.2 carries 10,950
raster images and effectively no vector geometry (1 curve, 0 lines
across 296 pages). The symbol artwork is pictures, not extractable
shapes, so a picture library would cover only the illustrated cases --
precisely the exhaustive-catalog error the principle above rules out.

CONFIRMED VS UNCONFIRMED: the bar-based echelon glyphs (I, II, III, X,
XX, XXX ...) extract from the manual's own text and are recorded as
confirmed. The smaller echelons use dot amplifiers drawn as images;
their definitions extract, their glyphs do not. Those carry
glyph_confirmed=False and NO glyph value. Filling one in from memory
would merge an assumption with cited fact, which is the one thing this
project's tier system exists to prevent.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional

_FM = "FM 1-02.2 (INCL C1), 23 January 2025"
_ECHELON_TABLE = f"{_FM}, Table 2-3 (Field B), pp. 15-17"
_CONSTRUCT_TABLE = f"{_FM}, Table 1-5, p. 8"
_FRAME_TABLE = f"{_FM}, Table 1-1, p. 2"


@dataclass(frozen=True)
class Echelon:
    name: str
    # None when the manual draws it as a dot amplifier image rather than
    # bar text -- never a guess. See module docstring.
    glyph: Optional[str]
    definition: str
    definition_source: str
    glyph_confirmed: bool
    glyph_source: Optional[str] = None
    # Dot-based amplifiers are drawn, not written, so they have artwork
    # cropped from Table 2-3 instead of a text glyph.
    asset: Optional[str] = None

    @property
    def is_renderable(self) -> bool:
        """True when the amplifier can actually be drawn -- either as
        bar text or as cropped artwork. Crew and detachment have
        neither: Table 2-3 shows no amplifier image on their rows."""
        return bool(self.glyph) or bool(self.asset)


@dataclass(frozen=True)
class MainFunction:
    """A Field A main function symbol (FM 1-02.2 para 2-19, Table 2-7).

    Two kinds, and the difference is doctrinal rather than incidental:
    some main functions are pictorial (infantry's crossed rifles) and
    some are letters drawn inside the frame (civil affairs is "CA",
    military police "MP"). A renderer must handle both.
    """
    name: str
    page: int                      # page in FM 1-02.2 where Table 2-7 shows it
    asset: Optional[str] = None    # cropped artwork in symbol_assets/, when pictorial
    letters: Optional[str] = None  # in-frame lettering, when letter-based

    @property
    def is_lettered(self) -> bool:
        return self.letters is not None

    @property
    def source(self) -> str:
        return f"{_FM}, Table 2-7 (Field A), p. {self.page}"


@dataclass(frozen=True)
class ConstructionStep:
    order: int
    action: str
    note: str
    source: str


@dataclass
class SymbolSpec:
    main_function: str
    echelon: Echelon
    designation: str
    sector1_modifier: Optional[str] = None
    sector2_modifier: Optional[str] = None
    citations: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)


# Table 2-3, in the manual's own order. Definitions are quoted or closely
# paraphrased from the table; the publication each definition cites is
# recorded separately from FM 1-02.2 itself, because the table attributes
# its definitions onward to ADP 3-90 and others.
ECHELONS: List[Echelon] = [
    Echelon("crew", None,
            "A small military unit that consists of all personnel operating a particular system.",
            "ADP 3-90 (via " + _ECHELON_TABLE + ")", False),
    Echelon("team", None,
            "A small group of persons associated by work or activity. Not to be confused with "
            "company team or brigade combat team.",
            _ECHELON_TABLE, False, asset="amp_team.png"),
    Echelon("squad", None,
            "A small military unit typically containing two or more fire teams.",
            "ADP 3-90 (via " + _ECHELON_TABLE + ")", False, asset="amp_squad.png"),
    Echelon("section", None,
            "A tactical unit of the Army and Marine Corps smaller than a platoon and larger than a squad.",
            "ADP 3-90 (via " + _ECHELON_TABLE + ")", False, asset="amp_section.png"),
    Echelon("platoon", None,
            "A subdivision of a company or troop consisting of two or more squads or sections.",
            "ADP 3-90 (via " + _ECHELON_TABLE + ")", False, asset="amp_platoon.png"),
    Echelon("detachment", None,
            "A tactical element organized on either a temporary or permanent basis for special duties.",
            "ADP 3-90 (via " + _ECHELON_TABLE + ")", False),
    Echelon("company", "I",
            "A unit consisting of two or more platoons, usually of the same type, with a headquarters "
            "and a limited capacity for self-support.",
            "ADP 3-90 (via " + _ECHELON_TABLE + ")", True, _ECHELON_TABLE),
    Echelon("battery", "I",
            "A company-size unit in a field artillery or air defense artillery battalion.",
            "ADP 3-90 (via " + _ECHELON_TABLE + ")", True, _ECHELON_TABLE),
    Echelon("troop", "I",
            "A company-size unit in a cavalry organization.",
            "ADP 3-90 (via " + _ECHELON_TABLE + ")", True, _ECHELON_TABLE),
    Echelon("battalion", "II",
            "A unit consisting of two or more company-, battery-, or troop-size units and a headquarters.",
            "ADP 3-90 (via " + _ECHELON_TABLE + ")", True, _ECHELON_TABLE),
    Echelon("squadron", "II",
            "A unit consisting of two or more troop-size units and a headquarters in a cavalry organization.",
            "ATP 3-20.96 (via " + _ECHELON_TABLE + ")", True, _ECHELON_TABLE),
    Echelon("regiment or group", "III",
            "A unit consisting of 2 or more battalions with a group or regimental headquarters.",
            _ECHELON_TABLE, True, _ECHELON_TABLE),
    Echelon("brigade", "X",
            "A unit consisting of two or more battalions and a headquarters company or detachment.",
            "ADP 3-90 (via " + _ECHELON_TABLE + ")", True, _ECHELON_TABLE),
    Echelon("division", "XX",
            "An echelon of command and tactical formation that employs brigade combat teams, "
            "multi-functional brigades, and functional brigades to achieve objectives on land.",
            "ADP 3-90 (via " + _ECHELON_TABLE + ")", True, _ECHELON_TABLE),
    Echelon("corps", "XXX",
            "An echelon of command and tactical formation that employs divisions, multi-functional "
            "brigades, and functional brigades to achieve objectives on land.",
            "ADP 3-90 (via " + _ECHELON_TABLE + ")", True, _ECHELON_TABLE),
    Echelon("theater army", "XXXX",
            "An echelon of command designated as the Army Service component command responsible for "
            "recommendations of allocation and employment of Army forces to a combatant commander.",
            "JP 3-31 (via " + _ECHELON_TABLE + ")", True, _ECHELON_TABLE),
    Echelon("army group", "XXXXX",
            "The largest formation of land forces, normally comprising two or more armies or army "
            "corps under a designated commander. Used in NATO or multinational operations.",
            "APP-06E (via " + _ECHELON_TABLE + ")", True, _ECHELON_TABLE),
    Echelon("theater", "XXXXXX",
            "The geographical area for which a commander of a geographic combatant command has been "
            "assigned responsibility.",
            "JP 1 Volume 1 (via " + _ECHELON_TABLE + ")", True, _ECHELON_TABLE),
]

# Several echelons share the company bar (battery, troop) and the
# battalion bar (squadron). A glyph alone cannot tell them apart -- it
# encodes size, not branch. The maneuver reading is the default; the
# alternatives stay reachable by name.
_GLYPH_DEFAULTS = {"I": "company", "II": "battalion"}

CONSTRUCTION_STEPS: List[ConstructionStep] = [
    ConstructionStep(1, "Choose appropriate frame shape",
                     "Standard identity and physical domain determine the frame.", _FRAME_TABLE),
    ConstructionStep(2, "Choose appropriate Main function symbol",
                     "From chapter 2 (units) or the relevant chapter.", _CONSTRUCT_TABLE),
    ConstructionStep(3, "Choose appropriate sector 1 modifier",
                     "Capability, e.g. armored (protection).", _CONSTRUCT_TABLE),
    ConstructionStep(4, "Choose appropriate sector 2 modifier",
                     "Mobility, e.g. wheeled high mobility.", _CONSTRUCT_TABLE),
    ConstructionStep(5, "Choose essential amplifier fields",
                     "e.g. Field B echelon, Fields H and M designators.", _CONSTRUCT_TABLE),
]


def echelon_by_name(name: str) -> Optional[Echelon]:
    target = (name or "").strip().lower()
    return next((e for e in ECHELONS if e.name == target), None)


def echelon_for_glyph(glyph: str) -> Optional[Echelon]:
    """Resolve an echelon amplifier glyph, e.g. "II" -> battalion.

    Returns None for anything unrecognised rather than guessing -- the
    chart reader depends on an unreadable amplifier staying unreadable.
    """
    g = (glyph or "").strip().upper()
    if not g:
        return None
    if g in _GLYPH_DEFAULTS:
        return echelon_by_name(_GLYPH_DEFAULTS[g])
    return next((e for e in ECHELONS if e.glyph == g), None)


def compose_symbol(
    main_function: str,
    echelon: str,
    designation: str,
    sector1_modifier: Optional[str] = None,
    sector2_modifier: Optional[str] = None,
) -> SymbolSpec:
    """Compose a symbol spec by applying the Table 1-5 grammar.

    Works for combinations the manual never illustrates -- that is the
    point of a grammar. Raises for an echelon that isn't in doctrine
    rather than inventing one.
    """
    ech = echelon_by_name(echelon)
    if ech is None:
        known = ", ".join(e.name for e in ECHELONS)
        raise ValueError(f"'{echelon}' is not an echelon in {_ECHELON_TABLE}. Known: {known}")

    warnings: List[str] = []
    if not ech.glyph_confirmed:
        warnings.append(
            f"The '{ech.name}' echelon amplifier is drawn as a dot symbol in the source and its "
            f"glyph was not confirmed from the manual's text. Its definition is cited; its glyph "
            f"must be confirmed against {_ECHELON_TABLE} before rendering."
        )

    citations = [_CONSTRUCT_TABLE, _FRAME_TABLE, ech.definition_source]
    if ech.glyph_source:
        citations.append(ech.glyph_source)

    return SymbolSpec(
        main_function=main_function,
        echelon=ech,
        designation=designation,
        sector1_modifier=sector1_modifier,
        sector2_modifier=sector2_modifier,
        citations=list(dict.fromkeys(citations)),
        warnings=warnings,
    )


# Table 2-7 (Field A), limited to the branches that appear in the orders
# this project handles. NOT the whole table -- FM 1-02.2 lists far more,
# and per the governing principle this is a grammar, so an unlisted
# branch is added here from the manual rather than improvised.
#
# `asset` entries were cropped from the manual by
# tools/extract_symbol_icons.py; `letters` entries are lettered symbols
# whose text extracted directly from the source.
MAIN_FUNCTIONS: List[MainFunction] = [
    MainFunction("infantry", 48, asset="infantry.png"),
    MainFunction("mechanized infantry", 48, asset="infantry_mechanized.png"),
    MainFunction("armor", 46, asset="armor.png"),
    MainFunction("anti-armor", 46, asset="anti_armor.png"),
    MainFunction("cavalry", 47, asset="cavalry.png"),
    MainFunction("reconnaissance", 47, asset="reconnaissance.png"),
    MainFunction("mortar", 48, asset="mortar.png"),
    MainFunction("field artillery", 45, asset="field_artillery.png"),
    MainFunction("air defense artillery", 44, asset="air_defense_artillery.png"),
    MainFunction("short-range air defense", 46, asset="short_range_air_defense.png"),
    MainFunction("engineer", 49, asset="engineer.png"),
    MainFunction("signal", 44, asset="signal.png"),
    MainFunction("interpreter", 43, asset="interpreter.png"),
    MainFunction("maintenance", 54, asset="maintenance.png"),
    MainFunction("psychological operations", 56, asset="psychological_operations.png"),
    # Lettered main functions -- drawn as text inside the frame.
    MainFunction("civil affairs", 56, letters="CA"),
    MainFunction("military police", 50, letters="MP"),
    MainFunction("ranger", 56, letters="RGR"),
]


def main_function_by_name(name: str) -> Optional[MainFunction]:
    target = (name or "").strip().lower()
    return next((m for m in MAIN_FUNCTIONS if m.name == target), None)
