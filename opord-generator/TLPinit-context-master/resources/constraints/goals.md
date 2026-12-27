# Goals

Read alongside `non-goals.md`. That file says what we are declining to build; this one says
what success looks like. A proposal that serves neither belongs in neither.

## The problem

Producing a company OPORD from a battalion order requires correctly parsing the BN order,
applying current unit doctrine/MTOE knowledge, developing a synchronized situation/threat/
friendly picture, and formatting the result to a schoolhouse standard — all before
instruction time goes toward the judgment the exercise is actually meant to teach (task
organization comprehension, IPB, COA development). Today this is done entirely by hand, and
doctrinal or formatting errors are easy to make and expensive to catch late, typically after
a grading pass.

No baseline time or error measurement has been taken yet. Unlike a fielded system with real
usage data, this project has no instrumented users to measure against. The success targets
further down are exactly that — targets to validate once real usage exists, not confirmed
baselines. Treat them as hypotheses, not facts.

## Primary goal

Produce a **99% complete, doctrinally-cited draft company OPORD** from an uploaded
battalion order, fast enough that a student or commander spends their time reviewing and
refining judgment calls rather than producing the document from scratch.

The system never auto-finalizes anything — the output is always a draft for a human to
review, edit, and use as they see fit. See `non-goals.md`.

## Supporting goals

### G-1 — Every generated fact is traceable to its source

Confirmed facts cite the doctrine paragraph or BN-order line they came from. This is why
Task Organization's `Unit.capabilities` vs `Unit.typical_capabilities` distinction exists,
and why every doctrine template carries an explicit ATP citation. See `data-model.md` and
`agent-design.md`.

### G-2 — Never let a guess pass as a fact

Where the source material is silent — e.g. ATP 3-90.1 Chapter 1 Section II doesn't give
tank-platoon vehicle counts — the system says so explicitly rather than filling the gap
with a plausible-sounding number. This is the single most load-bearing convention in the
whole project. See the working agreements in `CLAUDE.md`.

### G-3 — Help the student score against the certifying instrument

The end goal isn't "looks like an OPORD" — it's performing against the certifying grade
sheet: the **SOF Captains Career Course Company Operations Order Evaluation Sheet
(NOV23 v8)**, a 100-point *scored* instrument (not pass/fail) with 18 graded blocks, a
−10-per-missing-graphic penalty (7 required graphics), and a −31 automatic NO-GO
(fratricide, or decisive point not reached in 60 minutes). The instrument is stored at
`resources/reference/`.

The planned Rubric Compliance agent helps the student avoid bleeding points by flagging the
**presence or absence** of required elements — it does **not** assign a score. Scoring stays
entirely with the instructor, because the grading is deliberately fractional and subjective
(a missed sub-item is a quarter- or half-point judgment, not all-or-nothing; the instrument
anticipates 100% and typically receives ~80%). See `agent-design.md`.

### G-4 — Keep paragraphs synchronized

A friendly scheme of maneuver is meaningless if it isn't developed against an accurate
threat picture, and the threat picture is meaningless without an accurate situation. See
ADR-002 and ADR-003 in `adr.md` for how the pipeline enforces this by construction rather
than by convention.

### G-5 — Assume 100% strength (an assumption about readiness, NOT an exclusion of numbers)

Counts are firmly **in scope**. The tool must explicitly state the company's personnel
breakdown — total, officers, enlisted — and lay out major capabilities (weapons, vehicles,
equipment), because the certifying grade sheet grades the student on briefing exactly these
numbers. "100% strength" means only that the tool assumes the MTOE is fully manned and
equipped — it does not model degradation, casualties, or deadlined equipment. Full numbers,
assuming full strength. This is why doctrine templates carry major-capability data; the
"assume 100%" simplification is about readiness state, not about whether numbers appear.

## Targets (none measured yet)

No usage data exists yet — there is no instrumentation or audit tooling in place to confirm
any of these. They are targets, not measurements.

| Target | Aim |
| --- | --- |
| Time from BN order upload to full draft | Materially faster than manual drafting |
| Doctrinal citation coverage | 100% of "confirmed" facts cite a source |
| Rubric-presence flagging | Clean flagging against the SOF CCC evaluation sheet |
| Fabricated unit compositions | Zero |

## What this serves, in order

1. **The certification mission** — this schoolhouse is the sole institutional gate
   certifying junior-officer TLP proficiency, and planning an OPORD is integral to that
   certification. The standard is authoritative, not one instructor's preference; nothing in
   this tool should soften it for convenience. Operational units often abbreviate TLP under
   time pressure — the schoolhouse does not.
2. **Instructors** — enforce that mission; benefit from a draft that's already doctrinally
   cited, so feedback can focus on judgment rather than catching basic errors.
3. **Students** — benefit from spending time on judgment rather than transcription, but
   never at the expense of #1.
4. **(Explicitly future, out of current scope) broader Army use** beyond the schoolhouse —
   flagged as real long-term interest given enough time, training, and education on the
   tool, but not something the current design assumes. See `non-goals.md`.

## What we're betting on

- That a doctrinally-sourced draft is more useful to a student than a blank page, even
  though it will never be authoritative on its own.
- That explicitly flagging confirmed vs. typical vs. unspecified is more useful to a
  learner than a system that always sounds confident — part of the point is teaching
  students to notice that distinction themselves.
- That the sequential, locked-paragraph pipeline (ADR-002) is the right shape for a
  single-pass draft tool, even though it doesn't support live collaborative editing.
