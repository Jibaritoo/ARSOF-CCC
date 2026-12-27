# Slice 6 — Rubric Compliance (Agent 6)

**Status:** Implemented

## Name / Scope
Checks the draft against the certifying instrument: the SOF Captains
Career Course Company Operations Order Evaluation Sheet (NOV23) v8 —
18 graded blocks, 7 required graphics at −10 points each, and a −31
automatic NO-GO.

## A flagger, not a scorer
Scoring stays entirely with the instructor. The grading is deliberately
fractional and subjective — a missed sub-item is a quarter- or
half-point judgment, not all-or-nothing. A computed number would invent
precision the instrument does not have, and a student would optimise
against the number instead of the plan. Point values are carried only
so a student sees what a block is worth, never summed. Whether a NO-GO
occurred is explicitly instructor judgment.

It does not gate assembly. It reports to the **student**, before they
brief.

## Three states, not two
A block is *carrying content*, *awaiting the commander's input*, or
*missing entirely*. Marking a block addressed on a heading match alone
reported the 17-point scheme of maneuver and the 8-point situation
template as complete when both were empty prompt lists — the exact
opposite of what a gap-finder is for.

## Two scoping rules, both learned from false positives
- **Match within the block's own paragraph.** "Threat Warfighting
  Function — Sustainment" sits in Paragraph 1 and was satisfying block
  16 (Sustainment, Paragraph 4), telling a student their Paragraph 4
  was done when it did not exist.
- **Battalion context does not satisfy a company block.** Blue Plan
  extracts the battalion's intent and scheme as material to reason
  from; counting them marked blocks 13 and 15 complete while the
  company's own intent and scheme were still empty.

## Acceptance Criteria
- All 18 blocks, 7 graphics and both NO-GO conditions are carried, with
  point values and citations to the sheet.
- No score is ever produced, and the report says so.
- The three states are reported separately.
- Both scoping rules hold.

## Implementation / Tests
`opord/rubric.py` / `tests/test_rubric.py`
