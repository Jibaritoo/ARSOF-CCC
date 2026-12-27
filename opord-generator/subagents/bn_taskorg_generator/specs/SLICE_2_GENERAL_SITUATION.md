# Slice 2 — General Situation (Agent 2)

**Status:** Implemented

## Name / Scope
Produces the Situation paragraph (Para 1) of the company order by
extracting what the battalion order states and laying it into the
frameworks the grade sheet is marked against.

Covers grade sheet blocks 3 (Area of Operations, 3 pts), 4 (Terrain
Analysis / OAKOC, GTAO 2 + Analysis 5), 5 (Weather / VWPCT-H, 2 pts),
6 (Civil Analysis, 3 pts), 7 (Enemy Forces, 1 pt) and 11 (Friendly
Forces — higher mission and intent, 1 pt).

## What the battalion order actually gives us
Verified against the Tomahawk Strike order. Its Para 1 is cleanly
labelled, and **all five OAKOC aspects are stated explicitly** on pages
6–7, each under its own heading:

- `Obstacles:` — concrete walls, rubble, booby traps, IEDs
- `Avenues of Approach:` — MLK Freeway, Bragg Blvd, Ramsey Street…
- `Key terrains:` — Police Station (KT1), Courthouse (KT2)…
- `Observation and Fields of Fires:` — super-surface observation
- `Cover and Concealment:` — urban concealment, construction-dependent

Also present: Area of Interest (p6), Area of Operations with four
sub-objectives and grids (p6), a weather data table with BMNT/EENT/SR/
SS/MR/MS/Illum across D-2 to D+1 (p7), the general enemy situation and
enemy disposition two echelons up and one up (p7), and higher
commander's intent at division, BCT and battalion level (pp.10–11).

So this agent is **extractive**, not generative. Nothing here needs to
be invented.

## Description is extracted; effects and deductions are not
The grade sheet marks terrain, weather and civil analysis in columns:
*Description | Effects on ENY | Effects on FF | Deductions*. Only the
first column is stated in the battalion order.

The effects and deductions are the student's analysis. Per ADR-005
these are "structured analysis" — disciplined judgment applying a known
framework, checkable against it. This agent supplies the framework
populated with the confirmed description and leaves the analysis
columns as prompts, so the student does the thinking rather than the
transcription.

## Area of Influence comes from Task Organization
Area of Operations and Area of Interest are stated in the order. **Area
of Influence is capability-based** — what the company can actually
affect — so it is derived from the locked Task Organization output
rather than extracted. Where Task Organization is absent, the section
says so rather than guessing a radius.

## Acceptance Criteria
- Each extracted section cites the page it came from.
- All five OAKOC aspects are extracted separately, never merged into
  one "terrain" blob.
- An OAKOC aspect the order does not state is reported missing rather
  than silently omitted — the grade sheet marks all five.
- The weather table is parsed into rows per day, with the VWPCT-H
  factors the sheet names.
- Effects and deductions appear as prompts, not generated text.
- Area of Influence derives from Task Organization, and says so when
  Task Organization is unavailable.
- Enemy disposition two echelons up and one echelon up are separate
  sections, as the order and the sheet both treat them.

## Test Targets
- Extracting from the real Para 1 text yields AO, AI and all five OAKOC
  aspects, each with a page citation.
- A missing OAKOC aspect produces a stated gap.
- The weather table parses to one row per day with BMNT and EENT.
- Terrain sections carry effects/deductions prompts and no generated
  analysis.
- Area of Influence without Task Organization states the dependency.
- Every CONFIRMED section has a citation (enforced by the model).

## Dependencies
Slice 0 (document model), Slice 1 (Task Organization, for Area of
Influence).

## Implementation
`opord/agents/general_situation.py`

## Tests
`tests/test_general_situation.py`
