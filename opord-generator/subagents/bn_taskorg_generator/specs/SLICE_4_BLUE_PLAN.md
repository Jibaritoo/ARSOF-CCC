# Slice 4 — Blue Plan (Agent 4), Paragraphs 2–5

**Status:** Implemented

*Written after implementation, 2026-10-27 — see the note in Slice 3.*

## Name / Scope
Consolidates four paragraphs into one agent per ADR-006: once the COA
is chosen, the mission statement, scheme of maneuver, sustainment plan
and command relationships are expressions of the same decision. Covers
grade sheet blocks 12–17.

## The highest-value extraction in the tool
The battalion's **Tasks to Subordinate Units** contains the specific
task list for this company — the half page of a 54-page order actually
addressed to you, and where a company mission statement comes from. On
the real order A/4-23's ten tasks come from page 13, B/4-23's and
C/4-23's from page 14, with no bleed between them. A company the order
never addresses is flagged rather than left silently empty.

## What it will not write
The company's own mission statement, commander's intent, COA statement
and scheme of maneuver are `COMMANDER_INPUT`. The scheme of maneuver
alone is 17 points, more than any other block, and these four are the
judgment the schoolhouse certifies. Each arrives as doctrinal
sub-headings, with the battalion's task, intent and concept extracted
alongside as the material to reason from.

**This is a reversible decision.** Changing the tier to `RECOMMENDED`
and supplying generated bodies would make the tool draft a proposed
scheme the student rewrites. It has been raised with the SME and not
settled either way.

## Boundaries
Three of them, because a paragraph, a lettered sub-section and the
commander's intent all end at different things. A top-level paragraph
contains its own lettered sub-paragraphs, so stopping at the first one
left Paragraph 5 empty. The commander's intent *is* its expanded
purpose, key tasks and end state, so boundarying on those dropped the
section entirely.

## Acceptance Criteria
- The requesting company's tasks are extracted, cited, and free of
  other companies' tasks.
- Battalion mission, intent, concept, schemes and coordinating
  instructions are extracted with citations.
- Paragraphs 4 and 5 capture through their own sub-paragraphs.
- A paragraph answered only by a cross-reference is flagged.
- The four commander-input sections carry no generated body and name
  the graphics and point weights attached to them.

## Implementation / Tests
`opord/agents/blue_plan.py` / `tests/test_blue_plan.py`
