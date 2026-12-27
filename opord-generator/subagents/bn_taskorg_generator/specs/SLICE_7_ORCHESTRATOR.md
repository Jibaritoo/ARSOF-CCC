# Slice 7 — Final Orchestrator (Agent 7)

**Status:** Implemented (text; graphics assembly not built)

## Name / Scope
Runs every built agent in dependency order, assembles the order,
distils the WARNO and runs the rubric check. Assembly only, never
generation — it does not re-derive or improve content it has no domain
context on.

## Sequencing
Task Organization → General Situation → Threat Assessment → Blue Plan →
WARNO → rubric. The WARNO runs last because ADR-003 makes it a
distillation of locked output rather than an independently authored
paragraph.

## The rubric does not gate assembly
A draft with gaps is still a draft the student needs in hand. The check
reports; it never withholds the document.

## Acceptance Criteria
- Every built agent runs and locks, in dependency order.
- Order markdown, WARNO markdown and the rubric report are all produced.
- Confirmed sections carry their citations through to the assembled
  document.
- Commander-input sections reach the document as prompts, not silence.
- Absent Task Organization is stated, not hidden.

## Not built
Graphics assembly. Seven graphics are required by the sheet (−10 points
each) and none are produced yet, though the unit-symbol renderer
(Slice 1O) and the map georeferencing transform both exist and are
verified.

## How it is run
`python -m taskorg.cli start` (Slice 1L) runs it from the guided menu.

## Implementation / Tests
`opord/orchestrator.py` / `tests/test_orchestrator.py`
