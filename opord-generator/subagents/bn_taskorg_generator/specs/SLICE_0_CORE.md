# Slice 0 — Core OPORD Document Model and Pipeline

**Status:** Implemented

## Name / Scope
The shared spine every domain agent plugs into: a document model for a
company OPORD, a pipeline that sequences the seven agents with the
locking discipline ADR-002 requires, and the assembly step that turns
locked agent output into one document.

Not an agent itself. Task Organization (Slice 1) becomes the first
producer on this spine; Slices 2–7 follow.

## Why a spine first
Six agents remain unbuilt. Building them against an agreed document
model means each one produces `OPORDSection` objects and nothing else
has to change — the same seam that let Task Organization swap its
extractor without touching anything downstream.

## The five paragraphs
A company OPORD is five paragraphs. The model names them explicitly so
an agent declares which paragraph its output belongs to, and the
assembler never has to guess:

1. Situation
2. Mission
3. Execution
4. Sustainment
5. Command and Signal

Per ADR-006, Blue Plan produces paragraphs 2–5 together; the model still
tags each section with its own paragraph so assembly and the rubric can
address them separately.

## Provenance is carried, not assumed
Every section carries its tier (ADR-005), its citations, and whether it
requires commander input. This is the project's central discipline made
structural: a section cannot exist without declaring where it came from.

- `CONFIRMED` — traceable to the BN order or a cited doctrine paragraph
- `TYPICAL` — common-knowledge inference, always rendered unconfirmed
- `RECOMMENDED` — the system's own reasoned judgment, a proposal
- `COMMANDER_INPUT` — the model declines to generate it

That fourth value is new here and deliberate. A company's scheme of
maneuver is the student's own judgment, and it is the thing the
schoolhouse certifies. Fabricating one would not be a 99% draft; it
would be the tool doing the graded work. Sections marked
`COMMANDER_INPUT` are emitted as structured prompts with their
doctrinal sub-headings, so the student fills judgment rather than
formatting.

## Locking (ADR-002)
Agents run in dependency order. An agent's output locks once produced.
Regenerating an earlier agent clears every downstream agent's output
rather than patching in place, and the clearing is visible.

## Acceptance Criteria
- A section declares its paragraph, tier, citations, and whether it
  needs commander input; a section with no provenance cannot be built.
- A `CONFIRMED` section must carry at least one citation.
- A `COMMANDER_INPUT` section carries no generated body, only its
  prompt and sub-headings.
- The pipeline runs agents in dependency order and refuses to run an
  agent whose dependencies are not locked.
- Regenerating an agent clears all downstream output and reports what
  was cleared.
- Assembly emits the five paragraphs in order, with every section's
  tier visible in the rendering.
- A paragraph with no sections renders as an explicit gap, never as
  silence.

## Test Targets
- Building a CONFIRMED section with no citation raises.
- A COMMANDER_INPUT section rejects a body.
- Running an agent before its dependency is locked raises.
- Regenerating agent 2 clears 3–7 and names them.
- Assembly orders paragraphs 1–5 regardless of production order.
- An empty paragraph renders a stated gap.
- Tier labels appear in the rendered output.

## Dependencies
None. Slice 1 plugs into it.

## Implementation
`opord/models.py`, `opord/pipeline.py`, `opord/assembly.py`

## Tests
`tests/test_opord_core.py`
