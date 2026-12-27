# Slice 8 — COA Sketch (threat first)

**Status:** Threat sketch drafted from the order's own text. Friendly
sketch drafted in Slice 9. The judgment step (Slice 8B) is not built.

## Name / Scope
Draws a course of action sketch on a blank page: doctrinal symbols, no
map. Covers the "Sketch" half of grade sheet blocks 8 (threat) and later
14 (friendly).

## What makes a good COA sketch (SME, 2026-12-27)
1. **One level down.** A subordinate leader must be able to take the
   sketch away and know what their unit does in each phase. Two levels
   down only when the commander task-organized that way, such as a squad
   detached from 3rd Platoon as the reserve. Otherwise it gets unreadable.
2. **Built around the decisive point.** One sheet of paper; the phase
   with the decisive point gets the most space: Phase 3 for the friendly
   sketch, Phase 2 for the threat.
3. **Every phase is still shown.** The order can define them
   differently, but the friendly company default is four:
   1. Receipt of mission
   2. Movement, to the assault position
   3. Initiation of contact, until the main part of the mission is done
   4. Consolidation and reorganization / hasty defense

   The threat gets three, to keep it simple:
   1. Movement into the objective and setting up the defense
   2. Active defense
   3. Reconsolidation and reorganization
4. **Avenues of approach and directions of attack** show where the unit
   goes and how it gets there.
5. **The form drives the picture.** Offense: frontal attack, envelopment,
   penetration, infiltration, turning movement. Defense: perimeter,
   linear obstacle, defense in depth, and so on. In a frontal attack the
   units are side by side, the main effort does the hardest part, and
   supporting efforts support by fire, fix or suppress.
6. **The threat uses the same logic**, normally in a defense. Which one
   follows from the warfighting function analysis.
7. **The scheme of maneuver is this sketch on imagery**, with overlays.

## The split: judgment decides, Python draws
Everything drawn comes from a `CoaPlan`, a plain data object. Whoever
fills it (the order's text today, an AI step later, or a student) never
touches the drawing, and the drawing never makes a decision. `check()`
enforces the rules above on any plan, whoever wrote it.

## What this slice draws, and from where
- Form, purpose, decisive point, and each platoon's task, purpose and
  location: the order's most likely/probable enemy COA.
- Placement: relative, from the flank each supporting effort protects.
  Compared with the objective grids where the order gives them.
- Enemy action per phase: the Enemy row of the execution matrix. That
  row is written against the four friendly phases, so it is folded into
  the threat's three: friendly 1 is threat 1, friendly 2 and 3 are
  threat 2, friendly 4 is threat 3. The sketch shows which friendly
  phases each one covers.
- Reserve and reinforcement time: the order's text. When the order gives
  different times, all are shown and the conflict is flagged.

## What it will not invent
Boundaries, engagement areas, avenues of approach, obstacle locations,
observation posts, fire control measures and withdrawal routes. The sheet
wants them; the order does not place them. They are listed for the
student, and the sketch is therefore not counted as a completed graphic.

## Symbols still to verify
These graphics are drawn from general knowledge. The manuals' text has been
read for each; the figures have NOT been compared, so the sketch still
says to check them until the SME confirms.

| Graphic | Compare against | What the text settles |
| --- | --- | --- |
| Hostile frame | FM 1-02.2, Table 1-1, p. 2 | Nothing; the shape is figure only |
| Strong point | FM 1-02.2, Table 5-5, p. 160 | A kind of battle position; the drawing is figure only |
| Retain | FM 1-02.2, Table 6-1, p. 242; FM 3-90, Figure B-24, p. B-11 | Arrow direction has no significance; the symbol takes in the whole area retained (para B-55). The sketch does this |
| Decisive point | No entry found in FM 1-02.2 | The star and "DP" are a convention, not a cited symbol. SME to rule on it |

## Acceptance Criteria
- A plan needs exactly one main effort, a task and purpose per unit, a
  form, a decisive point, and its side's phases (friendly 4, threat 3).
- A unit more than one level down needs a stated reason.
- An order without a parseable enemy COA yields no sketch, not a guess.
- An enemy phase the order does not describe says so on the sketch.
- The output is an editable PowerPoint slide on letter paper.

## Implementation / Tests
`opord/graphics/coa_plan.py`, `opord/graphics/coa_sketch.py`,
`opord/agents/threat_sketch.py`, `taskorg/ingestion/execution_matrix.py`
/ `tests/test_coa_sketch.py`
