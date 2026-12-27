# Slice 3 — Threat Assessment (Agent 3)

**Status:** Implemented

*Written after implementation, 2026-10-27. This slice and Slice 4 were
built test-first but without a spec file, which departed from the
project's spec-first workflow. Recorded here so the reasoning does not
live only in docstrings.*

## Name / Scope
Produces the threat half of Paragraph 1. Covers grade sheet blocks 8
(Determine Threat COA, Data 5 + Sketch 2), 9 (Enemy Concept of
Operations, 2) and 10 (Situation Template, 8), and deepens block 7.

## What it draws on
Per the SME: the General Situation, the threat's own doctrinal template
— how that enemy fights according to doctrine — and the terrain, which
constrains what the enemy can actually do.

## The doctrine substitution rule
> "If we do not have doctrine for the enemy, then we use our own
> doctrine to determine."

Friendly doctrine encodes what is tactically sound given terrain and
capability, so absent the enemy's own it is the best available model of
competent behaviour. But a course of action derived that way is **not a
confirmed fact about the enemy**, and the student inherits the
assumption. Every product developed on a substituted template says so
in its own warnings. `threat_doctrine_available=True` removes the note.

## What the order gives, and does not
Verified against the real order. It states enemy composition, three of
six warfighting functions, the most likely course of action and the
enemy concept. It states **no** most-dangerous COA, **no** HVTL or
HPTL, and **no** situation template — the three heaviest analytical
products on the sheet. Those are developed, not extracted.

## The MDCOA must carry its reasoning
Listing a dangerous enemy action is not the product. An MDCOA that
stops at "the enemy could do X and it would be bad" gives a commander
nothing to act on. It must state the motive, what makes it dangerous to
friendly forces *and* to the enemy, why the enemy would reject it (the
risk that makes it the riskiest rather than the most likely), what
triggers it so the plan can avoid setting it off, and how it would be
identified — concretely, a change in enemy composition and disposition.

## Acceptance Criteria
- All six warfighting functions appear; unstated ones are flagged.
- MLCOA matches an order writing either "Most Likely" or "Most Probable".
- Enemy Concept is its own block, with purpose and decisive point.
- MDCOA carries all five reasoning elements plus its decision point.
- Every developed product states the doctrine substitution when it applies.
- HPTL states it cannot be finalised before the Blue Plan.
- SITTEMP states its 8-point weight and its −10 graphic penalty.

## Implementation / Tests
`opord/agents/threat_assessment.py` / `tests/test_threat_assessment.py`
