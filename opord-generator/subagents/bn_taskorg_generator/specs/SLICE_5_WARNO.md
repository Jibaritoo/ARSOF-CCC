# Slice 5 — Warning Order (Agent 5)

**Status:** Implemented

## Name / Scope
Produces the company Warning Order. Covers grade sheet block 1
(WARNO, 3 pts), whose sub-items are Initial Task Org, General
Situation, Tentative Mission, Execution, Sustainment, and Command and
Signal, issued IAW ATP 3-21.10.

## A distillation, not an authored paragraph (ADR-003)
A real WARNO trades completeness for speed because subordinates must
start moving before the full order exists. This tool has no such
constraint — it produces an after-the-fact draft — so it optimises
instead for **guaranteed alignment**: every fact in the WARNO is derived
from already-locked Situation, Threat and Blue Plan output.

The consequence is structural. This agent takes locked `OPORDSection`
objects as input, not the battalion order's text. It cannot introduce a
fact the rest of the draft does not already contain, which is what
makes a WARNO that contradicts the OPORD impossible by construction.

## It cannot distil what has not been written
Blue Plan leaves the company mission statement, commander's intent, COA
statement and scheme of maneuver as `COMMANDER_INPUT`. Until a student
fills those, the WARNO has nothing to summarise for Tentative Mission
or Execution.

Saying nothing there would be the worst outcome — a WARNO that looks
issued while its mission line is blank. So an unfilled source produces
an explicit note naming which section has to be written first. The
student sees the dependency, not a gap.

## Citations carry through
A distilled line inherits the citations of the section it came from. A
reader of the WARNO can still trace a fact to the battalion order page
it originated on, without the WARNO re-deriving anything.

## Acceptance Criteria
- Input is locked sections; the agent never reads the BN order directly.
- Each of the six sub-items is produced.
- A sub-item distilled from confirmed sections carries their citations.
- A sub-item whose source is still `COMMANDER_INPUT` says which section
  must be completed first, and states no content of its own.
- The agent introduces no fact absent from its input.
- Each sub-item distils only from its own paragraph. "Threat Warfighting
  Function - Sustainment" sits in Paragraph 1 and must never appear as
  the company's own sustainment (Paragraph 4).

## Test Targets
- Tentative Mission distils from the company mission statement once
  filled, and names it as a prerequisite while it is not.
- Initial Task Org distils from Task Organization sections.
- General Situation distils from enemy and terrain sections.
- Citations propagate from source sections.
- A WARNO built from an empty draft produces prerequisites, not silence.
- No section body contains text absent from the input sections.
- Enemy sustainment is excluded from the Sustainment line, and when it is
  the only match the line names its prerequisite instead.

## Dependencies
Slices 0, 1, 2, 3, 4 — all locked before this runs.

## Implementation
`opord/agents/warning_order.py`

## Tests
`tests/test_warning_order.py`
