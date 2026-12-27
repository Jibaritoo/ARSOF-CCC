# Non-Goals & Constraints

A non-goal is not a "later." It is a decision, with a reason, that should be re-argued
rather than quietly assumed away.

## Non-goals

### We are not building a live command-and-control system

This tool produces a draft for a student or commander to review and use as they see fit. It
does not issue orders to real units, does not integrate with any C2 system, and nothing it
produces is authoritative until a human reviews it. See ADR-002 (locked, sequential draft
generation) and ADR-003 (Warning Order as distillation, not live issuance) in `adr.md`.

### We do not auto-finalize anything

Every output is a draft. There is no "approve and transmit" action anywhere in this
system's scope.

### We are not building our own document-parsing pipeline indefinitely

The Task Organization module's extractor is a deliberate placeholder (regex/keyword-based)
— see `bn_taskorg_generator/README.md`. Replacing it with LLM-based extraction is expected,
but not yet done.

### We do not model strength degradation (but counts ARE in scope)

Counts are firmly in scope — the tool reports personnel (total/officers/enlisted), weapons,
vehicles, and major capabilities, because the certifying grade sheet grades the student on
briefing exactly those numbers (see `goals.md` G-5). What we do *not* do is model strength
degradation: casualties, deadlined equipment, partial manning. Every doctrine template
assumes 100% strength — full numbers, fully manned and equipped. The simplification is about
readiness state, not about whether numbers appear. See `specs/SLICE_1G.md` in the Task
Organization module.

### We do not model every unit type

Doctrine templates exist today only for: Infantry Rifle Company (IBCT and Stryker
variants), Infantry Battalion HHC, Armor Company, and Mechanized Infantry Company. Other
types (Cavalry, Field Artillery battery, Engineer company, etc.) fall back to a generic
"typical capability" keyword guess until their own doctrine is added the same rigorous way.
This is a known, growing list — not a complete one.

### We are starting with maneuver units only

Infantry (IBCT and Stryker) and Combined Arms/Armor/Mechanized Infantry are the deliberate
initial scope. Signal, Sustainment, Military Intelligence, and other branches are explicit
future scope — not attempted, not partially modeled, not stretched to fit. This matches the
instructor's actual grading authority (maneuver) and keeps every doctrine template held to
the same "real ATP, real citation" standard rather than reaching into branches nobody on
this project can verify against a graded standard yet. Revisit once maneuver is solid and
there's a subject-matter expert for the next branch the same way there is for maneuver now.

**Distinction that matters:** "Sustainment as a branch/specialty (out of scope)" is not the
same as "the Sustainment paragraph of the OPORD (in scope)." The OPORD's Para 4 (Sustainment
— classes of supply I–IX, medical evacuation, resupply, maintenance) is a graded block on
the certifying grade sheet and the tool must produce it. What's future scope is modeling
*sustainment-branch units* (e.g. a support battalion's internal structure) the way maneuver
units are modeled — not the sustainment paragraph a maneuver company briefs.

### We do not process classified material

Every doctrine source used is unclassified and publicly releasable, verified before use —
see the working agreements in `CLAUDE.md`. All source material to date is marked
"UNCLASSIFIED / FOR TRAINING ONLY" (the OPORD, its graphics, and the grade sheet). This
system has no mechanism to verify a user's clearance and will not be extended to accept
classified input.

### We do not guarantee real-time WARNO timing fidelity

A real Warning Order is issued early and rough, trading completeness for speed so
subordinate units can start moving before the full OPORD exists. This tool's WARNO is a
distillation produced *after* Situation/Threat/Blue Plan are locked (ADR-003) — optimized
for alignment with the final OPORD, not for the speed a live TOC needs. This is an explicit
tradeoff, not an oversight.

### We do not support live multi-user collaborative editing (yet)

The locked-paragraph pipeline (ADR-002) assumes one user driving one draft through to
completion in a single pass. Revisit if this ever needs to support multiple people editing
the same draft concurrently over time.

## Constraints

### Cost

Not yet defined. No production usage exists to measure against. Revisit once the pipeline
is fully built and real generation costs can be measured.

### Latency

Not a hard constraint today — this is a draft tool, not a real-time system, and there's no
live user waiting on a queue the way a fielded review system's users would be. Worth
revisiting only if real usage shows otherwise.

### Doctrinal accuracy

Every "confirmed" fact must trace to either the uploaded BN order or a cited doctrine
paragraph. Every "typical" fact must be visibly labeled unconfirmed. A fabricated fact
presented as confirmed is a bug, not an edge case — see `specs/SLICE_1H.md` in the Task
Organization module for the pattern this constraint is built from.

### Data residency / classification

Unclassified, publicly releasable sources only. No mechanism exists, or is planned, to
handle classified or FOUO/CUI material safely.

### Scale

Not yet defined — no real usage data exists. Single-user, single-draft-at-a-time is the
only scale this has been built or tested for.

## Assumptions we have not verified

- That the grade sheet can be codified into a checkable set of rules (needed for the Rubric
  Compliance agent). **Partially done:** the instrument (SOF CCC OPORD Evaluation Sheet,
  NOV23 v8) has been fully read and mapped — all 18 graded blocks, the −10-per-graphic
  penalties, the −31 no-go — and is stored at `resources/reference/`. Not yet turned into
  checkable code rules.
- That "confirmed vs. typical" capability framing is actually useful to a student, rather
  than noise they learn to ignore. Untested with real users.
- That locking paragraphs sequentially (rather than allowing live edits mid-pipeline)
  matches how students/commanders actually want to work. Assumed from the "99% draft,
  reviewed after" framing, not confirmed with users.
