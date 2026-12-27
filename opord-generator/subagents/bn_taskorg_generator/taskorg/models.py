"""
Core data contracts.

Every slice reads and writes these models. As long as a module's
input/output matches these shapes, it can be swapped out (e.g. the
heuristic extractor -> an LLM-backed extractor) without touching
anything else in the pipeline. This is also the boundary a future
API/web layer will serialize across.
"""

from __future__ import annotations

from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class UnitRelationship(str, Enum):
    ORGANIC = "organic"
    ATTACHED = "attached"
    DETACHED = "detached"
    GENERAL_SUPPORT = "general_support"
    DIRECT_SUPPORT = "direct_support"


class Unit(BaseModel):
    name: str
    echelon: Optional[str] = None
    relationship: UnitRelationship
    parent_unit: Optional[str] = None
    # For relationship == ATTACHED: OPCON / TACON / ADCON / ATTACHED.
    # None means the BN order didn't specify -- left unspecified
    # rather than guessed (Slice 1B).
    command_relationship: Optional[str] = None
    effective_time: Optional[str] = None  # e.g. "NLT 220600ZAUG26"
    notes: Optional[str] = None
    # Confirmed (Slice 1B/1D extraction): only what the BN order
    # explicitly states. Never inferred.
    capabilities: List[str] = Field(default_factory=list)
    # Typical/common-knowledge (Slice 1H): what a unit of this general
    # type usually brings (e.g. an engineer squad typically brings
    # breaching equipment), sourced from general Army knowledge rather
    # than a specific cited order or document. Always kept separate
    # from `capabilities` and rendered as explicitly unconfirmed --
    # never merged into the confirmed list.
    typical_capabilities: List[str] = Field(default_factory=list)
    # Descriptive tag, not a relationship category (Slice 1D): whether
    # this pairing is a recurring/habitual one (familiarity, speed),
    # per FM 4-95 distinct from and independent of GENERAL_SUPPORT vs
    # DIRECT_SUPPORT. A pairing can be General Support AND habitual.
    is_habitual: bool = False
    # Doctrinal subordinate elements two echelons down (e.g. a
    # company's platoons, each with their squads). Populated from
    # static doctrine templates (Slice 1G), not extracted from the BN
    # order -- the order only states *changes*, not baseline structure.
    subordinates: List["Unit"] = Field(default_factory=list)


Unit.model_rebuild()


class ValidationFlag(BaseModel):
    """A single gap or issue found while validating a BN order."""

    slice_id: str  # e.g. "1A", "1B", "1E"
    field: str
    message: str
    severity: str = "missing"  # missing | incomplete | warning


class GraphicControlMeasure(BaseModel):
    name: str
    type: Optional[str] = None
    present: bool = True
    notes: Optional[str] = None


class BNOrder(BaseModel):
    """Structured representation of a battalion order (Slices 1A/1B/1C/1D/1E)."""

    raw_text: str
    task_org_line_present: bool = False
    organic_units: List[Unit] = Field(default_factory=list)
    attached_units: List[Unit] = Field(default_factory=list)
    detached_units: List[Unit] = Field(default_factory=list)
    # Slice 1D: direct support and general support are distinct
    # doctrinal relationships and are tracked separately.
    direct_support_assets: List[Unit] = Field(default_factory=list)
    general_support_assets: List[Unit] = Field(default_factory=list)
    control_measures: List[GraphicControlMeasure] = Field(default_factory=list)
    validation_flags: List[ValidationFlag] = Field(default_factory=list)


class CompanyTaskOrg(BaseModel):
    """Generated company-level task organization (Slices 1B/1D/1G/1H/1I/1J/1K)."""

    company_name: str
    organic: List[Unit]
    attached: List[Unit]
    detached: List[Unit]
    direct_support: List[Unit]
    general_support: List[Unit] = Field(default_factory=list)
    # Slice 1G: doctrinal internal structure (platoons -> squads) for
    # the requesting company itself, from a static doctrine template.
    subordinate_structure: List[Unit] = Field(default_factory=list)
    company_type: Optional[str] = None
    references: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
