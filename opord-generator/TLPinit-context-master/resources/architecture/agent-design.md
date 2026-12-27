# Agent Architecture

## Pipeline

Sequential, with locked upstream inputs — see `adr.md` ADR-002. Each paragraph generates
once its dependencies are locked; regenerating an earlier paragraph clears everything
downstream rather than patching in place. This is a deliberate design choice for a
single-pass "99% draft" tool, not a live collaborative editor — see `goals.md` and ADR-002.

```
1. Task Organization (built)
     |
     v  (feeds Area of Influence specifically)
2. General Situation
     |
     v
3. Threat Assessment
     |
     v
4. Blue Plan (Friendly COA)
     |
     v
5. Warning Order   (distilled from 2+3+4 -- ADR-003, not independently authored)
     |
     +-->  6. Rubric Compliance  (flags surfaced to the STUDENT; does NOT block assembly)
     |
     v
7. Final Orchestrator (assembly)
```

### 1. Task Organization — built

See `bn_taskorg_generator/README.md` and its own `specs/SLICE_1A.md` through `SLICE_1L.md`
for full detail. Summary: ingests a BN order → validates completeness → consults static
doctrine templates (5 unit types currently) and common-knowledge capability keywords →
assembles a personalized, scoped task organization for the requesting company.

Feeds forward: the requesting company's organic/attached/detached/support units and
capabilities are a direct input to General Situation's Area of Influence — "what I can
effect with my company capabilities" is a function of what's actually in the task
organization.

### 2. General Situation — not built

Produces: Area of Operations (orient/trace/familiarize), Area of Interest
(threat-focused), Area of Influence (capability-focused, fed by Task Organization), enemy
situation overview, friendly situation, OAKOC analysis, weather analysis, civil
considerations.

Consumes: BN order, doctrine, Task Organization output.

### 3. Threat Assessment — not built

Produces: general enemy situation two echelons up, one echelon up, and the threat the
company is actually facing; that threat's own composition & strength (its own task
organization, in effect); threat warfighting function analysis; HVT list; HPTL; threat
concept of operations; threat most-likely COA (scheme of maneuver) and most-dangerous COA;
COA sketch; enemy scheme-of-maneuver graphic.

Consumes: General Situation's enemy-situation overview. Cannot meaningfully run before
General Situation is locked.

### 4. Blue Plan (Friendly COA) — not built

Deliberately consolidates four of the five real OPORD paragraphs — Mission (Para 2),
Execution (Para 3), Sustainment (Para 4), and Command & Signal (Para 5) — into one agent,
rather than giving each its own. See ADR-006 for the rationale (they're developed in
cohesion, not independently) and what would force splitting them apart later.

Produces, grouped by the paragraph each belongs to:
- **Mission (Para 2)** — two-echelons-up mission/intent, battalion mission/intent, and the
  company mission statement itself: the single 5 W's sentence (who/what/when/where/why).
  The most important sentence in the whole OPORD — no fluff, no hedging.
- **Execution (Para 3)** — commander's intent, expanded purpose, key tasks, end state; COA
  statement; concept of the operation; scheme of maneuver (how the company shoots/moves/
  communicates); coordinating instructions; scheme of fires; scheme of information
  collection; COA sketch; macro and micro scheme-of-maneuver graphics; SOSRA sketch.
- **Sustainment (Para 4)** — the sustainment plan: classes of supply and resupply,
  transportation, medical evacuation and casualty collection, maintenance, personnel
  services. Ensures the force can keep operating, not just execute the initial scheme of
  maneuver.
- **Command & Signal (Para 5)** — command relationships, succession of command, and the
  communications plan (signal instructions, SOI, PACE plan).

Consumes: General Situation (terrain/OAKOC/civil considerations) **and** Threat Assessment
(threat's most-likely/most-dangerous COA) — the friendly scheme of maneuver is developed in
reaction to the threat COA, not independently. This is the synchronization point most at
risk if paragraphs aren't properly sequenced — see ADR-002's rationale.

### 5. Warning Order — not built

A distillation, not an independently-authored paragraph. Real WARNOs trade completeness for
speed because subordinate units need to start moving before the full OPORD exists; this
tool has no such constraint (it produces an after-the-fact draft, not a live order), so it
instead optimizes for guaranteed alignment with the final OPORD by deriving every fact in
the WARNO from the already-locked Situation, Threat, and Blue Plan paragraphs. See ADR-003
for the full reasoning and the explicit tradeoff this accepts.

### 6. Rubric Compliance — not built

Checks the completed draft against the certifying grade sheet: the **SOF Captains Career
Course Company Operations Order Evaluation Sheet (NOV23 v8)** — a 100-point instrument with
18 graded blocks, a −10-per-missing-graphic penalty (7 required graphics: WARNO, GTAO, ENY
COA Sketch, ENY SITTEMP, FF COA Sketch, FF SOM, SOSRA), and a −31 automatic NO-GO
(fratricide, or decisive point not reached in 60 min).

**This agent is a presence/absence flagger, NOT a scorer.** It runs once the draft is
complete (it needs the full picture to check against) but does **not** gate the Final
Orchestrator's assembly — the two can proceed independently. It flags whether required
elements are present and whether a required deduction point has been addressed, surfaced to
the **student** before they brief, not to the instructor as a pass/fail gate. Scoring stays
entirely with the instructor, because the grading is deliberately fractional and subjective
(a missed sub-item is a quarter- or half-point judgment, not all-or-nothing; the instrument
anticipates 100% and typically receives ~80%).

Cross-paragraph consistency is part of this agent's job (see below): tracing that a threat
conclusion identified upstream is actually actioned in the plan downstream.

### 7. Final Orchestrator — not built

Assembly only, not generation. Sequences the already-built output (text and graphics) from
each domain agent into one final document/deck, in order, with a title section and any
needed front matter. Deliberately does not re-derive or regenerate content it doesn't have
domain context on — see ADR-004 (Graphics Architecture).

## Shared conventions across all agents

- **Cite sources.** Every domain agent must distinguish confirmed (traceable to the BN
  order or a cited doctrine paragraph) from typical/inferred, the same way Task
  Organization's `capabilities` vs. `typical_capabilities` fields do. See `goals.md` G-1/G-2.
- **Graphics are owned by the domain agent that produces them, not centralized.** Each
  agent builds its own slide(s)/graphic(s) using a shared, thin styling module for visual
  consistency; the Final Orchestrator sequences already-built slides rather than
  regenerating them. See ADR-004.
- **Never guess.** If a source is silent on a specific fact — a quantity, a name, a
  relationship — the system says so explicitly. This is the single convention every other
  one in this file exists to serve.

## Analytical traceability — What / So What / Therefore

Threat Assessment (and later, Blue Plan) analysis is not free text — it's a structured,
citable chain, matching how this is actually graded:

- **What** — a fact. Either Confirmed (traces to the BN order or a cited doctrine
  paragraph) or explicitly Typical/unconfirmed.
- **So what** — the implication, derived by applying a known analytical framework (e.g.
  weapon employment doctrine, OAKOC) to the What. Judgment, but disciplined — the framework
  is checkable even if the specific conclusion has some latitude.
- **Therefore** — the prediction/conclusion, which must follow from the So What, which must
  follow from the What.

**Effort is scaled by the grade sheet, NOT applied uniformly.** Full What/So What/Therefore
is required only where the certifying grade sheet (SOF CCC OPORD Evaluation Sheet, NOV23 v8)
marks a *real deduction* — which is the same place a "great Soldier" (vs. a merely "good"
one who only states facts) would slow down and reason. Threading the full chain on every
fact would make a one-hour brief impossible and is explicitly NOT the standard. The tool
must be *capable* of full W-SW-T reasoning (this is the "extract-analyze-generate" leap
beyond simple "extract-and-generate"), but *applies* it proportionally: a 17-point Scheme
of Maneuver earns full reasoning; a 1-point Task Org line is state-and-present. The grade
sheet's own point weighting and deduction map is the good-Soldier/great-Soldier boundary,
drawn by the instructor in points — the tool follows it rather than deciding "W-SW-T
everywhere vs. nowhere" as a global switch.

A Therefore with no traceable So What behind it, or a So What with no traceable What, is a
defect wherever the chain IS required.

## Three-tier fact labeling

Extends Task Organization's existing Confirmed/Typical split (see `data-model.md`) with a
third tier needed once synthesis (not just extraction) enters the pipeline:

1. **Confirmed** — traces to the BN order or a cited doctrine paragraph.
2. **Typical** — generic common-knowledge guess, unconfirmed, and (per Task Organization's
   own `common_capabilities.py`) meant to visibly shrink over time as more unit types get
   real doctrine templates rather than a keyword guess. See `non-goals.md` for which unit
   types don't have real templates yet.
3. **Recommended** — the system's own synthesized judgment (a COA, a scheme of maneuver
   choice). Explicitly framed as a proposal for the commander/student to accept, modify, or
   reject — never presented with Confirmed's certainty. See ADR-005 for how this tier itself
   splits into hard constraints, structured analysis, and genuinely open recommendation.

## Deductions must be real, actioned, and planned for

A flagged deduction must reference an actual doctrinal/grade-sheet requirement — never
invented jargon. And a deduction identified upstream must be *actioned downstream*: if
analysis identifies something (e.g. a threat sniper position), the plan must address it,
and the grade sheet's deduction columns are where the instructor genuinely expects to see
that follow-through. This is the cross-paragraph consistency requirement immediately below,
stated from the grading side.

## Cross-paragraph consistency — a real Rubric Compliance requirement, not just formatting

A Therefore conclusion raised in Threat Assessment (e.g. "enemy will likely emplace a sniper
position overlooking the police station") must be traceable to where it's addressed in Blue
Plan's scheme of maneuver. An identified threat that never resurfaces downstream is a real,
checkable defect — not a style note. This means Rubric Compliance's job is not just "is
Annex C present, is the format right" (as originally scoped) — it includes tracing every
Therefore conclusion from Threat Assessment forward and confirming Blue Plan explicitly
answers it. This is closer in shape to a graph-traversal/consistency check than a checklist,
and should be designed as such when this agent is built.

## Graphics — three distinct capabilities, honest about confidence

"Graphics" has been used loosely to mean one thing; it's actually three genuinely different
capabilities, and conflating them is a mistake. Military symbology (ADP 1-02 / MIL-STD-2525)
is a formal language — a universal standard read across units and even foreign partners —
not decoration or freehand drawing. For roughly half of what a student produces, the graphic
*is* the product; text only goes so far.

1. **Reading / interpreting** an existing graphic — extract structured meaning from an
   overlay (this red diamond at this grid is an enemy platoon; this arrow is their scheme of
   maneuver; this line is a phase line). Spatial + symbolic reasoning over an image. The
   hardest of the three, genuinely at the frontier, and the schoolhouse has tried AI
   graphic-reading unsuccessfully. Treated as **experimental and unreliable today**.
   Candidate reliability mechanisms, none chosen yet:
   - a vision-capable model assigned deliberately to this task (not assumed from a
     text model)
   - multi-run consensus (read 2–3 times; trust only what's consistent; flag disagreement)
   - human-in-the-loop confirmation (the tool asks the user to confirm what a graphic says)
   - deliberate one-graphic-type-at-a-time training with instructor-provided reference
     examples (the same method that worked for doctrine templates — GTAO, then SITTEMP, then
     COA sketch, each verified before the next)

2. **Generating** doctrinally-correct symbols — produce a task-org chart or COA sketch with
   *correct* symbols (right echelon, right branch, right friendly/enemy/attached framing),
   not a table or rough sketch. The tractable near-term target; standard-driven and testable
   against the Cut Sheet's Slide 3 as ground truth. This is the Slice 1J upgrade — the
   current PPTX generator produces a table, not symbols.

3. **Understanding-before-analysis** — the architectural consequence of #1's unreliability:
   a graphic can carry a fact the text does not, so analysis downstream of a graphic
   inherits whatever confidence the read had. If reading was unreliable or skipped, the
   analysis must say so.

**Non-negotiable principle:** a fact that exists only in a graphic is *never silently
dropped*. The tool either reads it with flagged confidence, or explicitly tells the user
"there is information in this graphic I could not extract — review it yourself." A silent gap
— text analysis that looks complete but is missing what only the graphic showed — is the
actual danger, worse than an honest "I couldn't read this."

**Sequencing:** pursue generation (#2) first as the buildable win; treat reading (#1) as its
own experimental track with the honesty principle above; never let #3 produce confident text
on top of an unreliable or absent read.

## Scope: maneuver first, deliberately

Doctrine sourcing so far (and the near-term plan) covers maneuver units only — Infantry
(IBCT and Stryker), Combined Arms/Armor/Mechanized Infantry. Signal, Sustainment, Military
Intelligence, and other branches are explicitly future scope, not attempted yet — see
`non-goals.md`. This matches the instructor's actual grading authority (maneuver) and keeps
every doctrine template held to the same "real ATP, real citation" standard rather than
stretching into branches nobody on this project can verify against a graded standard yet.

## Known gap carried forward from Task Organization

Task Organization's "Confirmed" citations currently point at the *document/section* level
(e.g. "ATP 3-21.20, Ch.1 Sec.II") rather than the specific paragraph a fact came from within
that section, and BN-order-derived facts cite "the attachments block" rather than a specific
line. This is a real traceability gap, not yet fixed — worth tightening before this citation
pattern propagates into five more modules. Tracked here rather than silently carried
forward.

## Known correction: General Support, not Habitual (doctrinal category error)

Task Organization currently tracks **Direct Support** and **Habitual Support** as its two
support categories. This is doctrinally backwards and must be corrected when we return to
the Task Org code:

- Per FM 4-95, **General Support (GS)** is a *formal doctrinal support relationship* —
  support to the supported force as a whole, positioned and prioritized by the parent HQ,
  not tied to a specific subordinate. The certifying grade sheet grades "Direct/General
  Support," so GS is a real, graded category.
- **Habitual** is explicitly *not* a formal support or command relationship — it's a
  recurring task-organization *pairing pattern* (familiarity/interoperability), which does
  not override GS or DS.

So the tool modeled a non-doctrinal convenience term (Habitual) as a first-class category
and omitted an actual doctrinal one (GS) that the grade sheet checks. Fix, when we return to
Task Org: **track General Support as a support relationship alongside Direct Support; demote
Habitual to a descriptive attribute** ("this pairing is habitual"), not a category of its
own. Blast radius is ~7 spots across models/generation/extraction plus tests and one spec —
contained and TDD-able. Decision confirmed with the instructor: go with General Support.

## Human-in-the-loop gates

Task Organization's "which company are you" prompt is the first instance of this pattern —
worth generalizing as agents beyond it are built. Not yet specified for the other six
agents.

## Retry / failure handling

Not yet decided for any agent beyond Task Organization, where extraction is currently a
single-pass regex/keyword placeholder with no retry logic — see `bn_taskorg_generator/
README.md`'s "known placeholder" note. Revisit once LLM-based generation is added to any
agent; that's when transient-failure retry logic becomes relevant.

## Why it's built this way

A 99% draft is only worth trusting if a reader can tell which 1% still needs their
judgment. Every convention above — citation, confirmed-vs-typical labeling, locked
sequential generation, WARNO-as-distillation — exists to make that 1% visible rather than
to make the system sound more confident than the source material actually supports.
