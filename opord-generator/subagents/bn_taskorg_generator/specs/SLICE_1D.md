# Slice 1D — Identify Support Assets (Direct + General Support)

**Status:** Implemented (direct support and general support tracked
independently, folded in from what was originally a standalone slice)

*(Doctrinal correction: this used to track "Habitual Support" as a
category. Per FM 4-95, that was backwards — **General Support (GS)**
is the actual formal support relationship (support to the whole
formation, positioned/prioritized by the parent HQ), which the
certifying grade sheet checks as "Direct/General Support". "Habitual"
is not a formal relationship at all, just a recurring pairing pattern
for familiarity/speed — it doesn't override GS or DS. `Unit.is_habitual`
now carries that as a descriptive tag on any unit, independent of
whether the unit is Direct or General Support.)*

## Name / Scope
Receive battalion order, read and dissect general and direct support
assets. These are doctrinally distinct relationships and are tracked,
extracted, validated, and rendered independently — never merged into
one combined list. Separately, note whether a given pairing is habitual
(a recurring, familiar pairing) — this is a descriptive tag on the
unit, not a category of its own.

## Acceptance Criteria
- BN order is read.
- Direct support assets are identified.
- General support assets are identified.
- Missing direct support and missing general support are flagged
  independently (an order can have one without the other).
- A unit tagged as a habitual pairing (`HAB`/`HABITUAL` verb in the BN
  order) has `Unit.is_habitual = True`, regardless of whether it's
  Direct or General Support. A plain `GS` verb (no habitual note)
  leaves `is_habitual = False`.

## Test Targets
- A unit listed under "Direct Support:" ends up in
  `direct_support_assets`, not `general_support_assets`, and vice versa.
- Validation flags for each are independent.
- A unit extracted with a `HAB`/`HABITUAL` verb has `is_habitual = True`;
  one extracted with a plain `GS` verb has `is_habitual = False`.

## Dependencies
Slice 1A (requires a parsed `BNOrder` to inspect).

## Implementation
`taskorg/analysis/support_assets.py` — `identify_support_assets()`
`taskorg/ingestion/extractor.py` — separate heading blocks

## Tests
`tests/test_attachments_and_support.py`, `tests/test_extractor.py`

