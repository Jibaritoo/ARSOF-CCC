# User Stories

Roles: **student/commander** (the person running the tool and producing a draft) and
**instructor** (grades the resulting OPORD against the certifying instrument — the SOF CCC
OPORD Evaluation Sheet, NOV23 v8, stored at `resources/reference/`). No
authentication/authorization system exists yet — see `auth.md` — so these stories describe
capability, not permission.

Format: **As a** \<role\>, **I want** \<capability\>, **so that** \<benefit\>.

---

## Student/Commander

### US-01 — Upload a BN order and get a starting draft

As a student, I want to upload my battalion order and receive a full draft company OPORD,
so that I can spend my time refining judgment calls instead of producing the document from
scratch.

### US-02 — Know which facts are confirmed vs. assumed

As a student, I want every generated fact labeled as confirmed-from-source or
typical/unconfirmed, so that I know exactly what I need to verify before using the draft.

*Notes:* This is G-1/G-2 in `goals.md`. Backed by `Unit.capabilities` vs.
`Unit.typical_capabilities` in Task Organization's data model. **Forward note:** once
synthesis agents exist (Threat, Blue Plan), this becomes *three* tiers — Confirmed / Typical
/ Recommended — per ADR-005. The story holds; the label set grows.

### US-03 — Say which company I am

As a student, I want to specify which company I command, so that my task organization,
capabilities, and (eventually) situation/threat/blue-plan paragraphs are all scoped
correctly to my unit rather than the whole battalion.

*Notes:* Implemented — see `specs/SLICE_1K.md` in the Task Organization module.

### US-04 — Get an accurate task organization even for non-line companies

As a student commanding an HHC, I want my task organization to reflect actual HHC structure
(medical/mortar/scout/sniper), not a rifle company's structure, so that the draft is usable
rather than actively wrong.

*Notes:* `specs/SLICE_1G.md` — this was a real bug caught via live testing, not a
hypothetical.

### US-05 — See what an attached unit brings, even if the order doesn't spell it out

As a student, I want an attached unit's likely capabilities suggested (clearly marked
unconfirmed) even when the BN order doesn't state them explicitly, so that I don't have to
already know doctrine cold to get a useful draft.

*Notes:* `specs/SLICE_1H.md`.

### US-05b — State the numbers I have to brief

As a student, I want my company's personnel totals (total, officers, enlisted), weapons,
vehicles, and major capabilities stated explicitly in the draft, so that I can brief the
exact numbers the grade sheet checks — assuming 100% strength.

*Notes:* This is the counts requirement from `goals.md` G-5 and the grade sheet's Task Org
block (rows 18–23). Counts are in scope; "100% strength" is a readiness assumption, not an
exclusion of numbers — see `non-goals.md`.

### US-06 — Get a synchronized draft, not five disconnected paragraphs

As a student, I want my friendly scheme of maneuver developed against the actual threat COA
the system generated, not independently, so that the draft doesn't contain paragraphs that
contradict each other.

*Notes:* ADR-002 (locked sequential generation).

### US-07 — Get a WARNO that matches my OPORD

As a student, I want the Warning Order distilled from my locked Situation/Threat/Blue Plan
paragraphs, so that it can't drift from what the final OPORD actually says.

*Notes:* ADR-003.

### US-08 — Redo an earlier paragraph deliberately

As a student, I want to explicitly regenerate from an earlier paragraph forward if I change
something upstream, so that I understand redoing it has a real cost (everything downstream
regenerates), rather than the system silently patching things.

*Notes:* ADR-002 consequence.

---

### US-08b — Produce my required graphics as doctrinally-correct symbols

As a student, I want the tool to generate my task-org chart and operational graphics using
correct military symbology (per ADP 1-02 / MIL-STD-2525 — echelon, branch, framing), not a
table or a rough sketch, so that I have usable required products and don't eat a −10 penalty
per missing graphic.

*Notes:* Military symbology is a formal standard, not decoration — it's a universal language
read across units and even foreign partners. This is the Slice 1J upgrade (the current PPTX
generator produces a table, not symbols). The grade sheet requires 7 graphics (WARNO, GTAO,
ENY COA Sketch, ENY SITTEMP, FF COA Sketch, FF SOM, SOSRA), each −10 if missing. Testable
against the Cut Sheet's Slide 3 as ground truth. See `agent-design.md` → Graphics.

### US-08c — Not have graphic-only information silently dropped

As a student, I want the tool to either read information that exists only in a graphic (with
its confidence flagged) or explicitly tell me it couldn't, so that my text analysis is never
silently missing something the graphic shows.

*Notes:* Graphics sometimes carry facts the text doesn't. Reading tactical graphics reliably
is experimental and unproven today (the schoolhouse has tried AI graphic-reading
unsuccessfully) — candidate approaches include a vision-capable model, multi-run consensus,
human-in-the-loop confirmation, and deliberate one-graphic-type-at-a-time training. No
approach chosen yet. The non-negotiable principle: a graphic-only fact is never silently
skipped — it's read-with-flagged-confidence or flagged-for-human-review. See
`agent-design.md` → Graphics.

---

## Instructor

### US-09 — (student-facing) Flag missing rubric elements before I brief

As a student, I want to see which required rubric elements are absent from my draft before I
brief, so that I don't lose easy points on things a checklist could have caught.

*Notes:* Corrected from an earlier framing that made this an instructor-facing "does this
pass" gate. The Rubric Compliance agent is a **presence/absence flagger the student uses**,
not a scorer and not an instructor gate — the instructor still grades live off the brief,
and scoring stays entirely with the instructor (see `goals.md` G-3, `agent-design.md`).
Placed under "Instructor" historically but it serves the student; kept here with this note
rather than renumbering.

### US-10 — See doctrine citations, not just assertions

As an instructor, I want every doctrinally-sourced fact in a student's draft to show its
citation, so that I can verify neither the student nor the tool fabricated something that
merely sounds plausible.

*Notes:* G-1/G-2 in `goals.md`.

---

## Deliberately not stories (yet)

- "As a commander, I want this integrated with my unit's live TOC systems" — out of scope,
  see `non-goals.md`.
- "As a student, I want the tool to auto-submit my assignment" — no auto-finalization
  anywhere in this system.
- "As an instructor, I want to edit a student's draft directly in the tool" — no
  multi-user/live-collaboration support yet.
