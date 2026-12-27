# Slice 1C — Identify Detached Units

**Status:** Implemented

## Name / Scope
Receive battalion order, read and dissect detached units.

## Acceptance Criteria
- BN order is read.
- Detached units are identified.
- Missing detached information is flagged.

## Test Targets
- Validate detached units are listed.
- Flag missing detached elements.

## Dependencies
Slice 1A (requires a parsed `BNOrder` to inspect).

## Implementation
`taskorg/analysis/detached.py` — `identify_detached_units()`

## Tests
`tests/test_attachments_and_support.py`
