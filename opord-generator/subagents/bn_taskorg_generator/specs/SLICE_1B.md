# Slice 1B — Identify Attached Units

**Status:** Implemented (now includes command relationship typing)

## Name / Scope
Receive battalion order, read and dissect attached units — including
which command relationship applies (OPCON / TACON / ADCON / plain
ATTACHED). Typing the relationship is part of identifying the
attachment, not a separate concern, so this folds in what was
originally tracked as a standalone slice.

## Acceptance Criteria
- BN order is read.
- Attached units are identified.
- Missing attached information is flagged.
- Each attached unit's command relationship (OPCON/TACON/ADCON/
  ATTACHED) is captured when the order states it, left unspecified
  (never guessed) when it doesn't.
- **The relationship is rendered with the responsibility it confers on
  the receiving unit, not as a bare label.** Which relationship applies
  determines what the parent unit is actually on the hook for, and that
  consequence — not the acronym — is what a company commander has to
  act on. Definitions below are as stated by the SOF CCC instructor
  (project SME):
  - **OPCON** — authority to execute missions and employ forces
    operationally; temporary and mission-focused.
  - **TACON** — authority to direct tactical movements and maneuvers;
    limited in scope and location.
  - **ADCON** — authority over administrative, logistical and support
    functions; ensures readiness and sustainment.
- **A stated command relationship is captured wherever it appears, not
  only in the `Attached:` block.** If the order explicitly states that a
  unit is OPCON, TACON or ADCON, that must appear explicitly in the
  produced task organization — including for detached elements and for
  direct/general support assets. Dropping it because of which heading
  it sat under is a silent-drop defect, not a formatting detail.
- **Plain `ATTACHED` is deliberately NOT glossed.** The SME supplied
  definitions for the three above; inventing a fourth would merge a
  guess with cited fact, which this project forbids. It renders as the
  bare label until a sourced definition exists.

## Test Targets
- Validate attached units are listed.
- Flag missing attached elements.
- A unit listed as "OPCON to X" is tagged command_relationship=OPCON
  (same for TACON, ADCON, ATT).
- Rendered text for an OPCON/TACON/ADCON element states the
  responsibility conferred, not just the acronym.
- ADCON's rendering mentions sustainment/readiness — the case where
  getting it wrong costs the receiving commander the most.
- Plain ATTACHED renders as the bare label, with no invented gloss.
- A unit whose relationship the order never stated renders with no
  relationship text at all (unchanged, never guessed).

## Dependencies
Slice 1A (requires a parsed `BNOrder` to inspect).

## Implementation
`taskorg/analysis/attached.py` — `identify_attached_units()`
`taskorg/ingestion/extractor.py` — command relationship verb capture

## Tests
`tests/test_attachments_and_support.py`, `tests/test_extractor.py`

