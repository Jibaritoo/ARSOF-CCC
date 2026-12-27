# Data Model

## Current state

Only the Task Organization module has a real data model today — see
`bn_taskorg_generator/taskorg/models.py`, summarized below. Situation, Threat Assessment,
Blue Plan, Warning Order, Rubric Compliance, and the Final Orchestrator have no data model
yet. Each will need one, and each is expected to consume Task Organization's output rather
than duplicate it — see `agent-design.md` for the pipeline's data flow.

## Task Organization entities

### UnitRelationship (enum)
`organic` | `attached` | `detached` | `general_support` | `direct_support`

*Code catch-up pending:* the running code currently has `habitual` where this shows
`general_support`. Per FM 4-95, General Support (GS) is the formal support relationship the
grade sheet checks; "habitual" is only a recurring pairing pattern, demoted to a descriptive
tag. This spec shows the corrected target; the ~7-spot code fix is tracked in
`agent-design.md` → "Known correction: General Support, not Habitual."

### Unit

| Field | Type | Notes |
| --- | --- | --- |
| `name` | string | |
| `echelon` | string? | e.g. "platoon", "squad", "section", "team" |
| `relationship` | UnitRelationship | |
| `parent_unit` | string? | Which company this element is tasked to/from |
| `command_relationship` | string? | OPCON / TACON / ADCON / ATTACHED — never guessed if the order doesn't state it |
| `effective_time` | string? | |
| `notes` | string? | |
| `capabilities` | string[] | **Confirmed only** — stated explicitly in the BN order. Never inferred. |
| `typical_capabilities` | string[] | Common-knowledge guess by unit-type keyword. Always kept separate from `capabilities`, always rendered as unconfirmed. |
| `subordinates` | Unit[] | Recursive — doctrinal two-echelon breakdown (e.g. platoon → squads) |

### BNOrder

Holds raw text, a `task_org_line_present` flag, and lists of organic/attached/detached/
direct-support/general-support units, plus control measures and validation flags.

### CompanyTaskOrg

The final assembled, personalized output for one requesting company: organic entry, scoped
attached/detached/direct-support/general-support lists, doctrinal `subordinate_structure`,
`company_type`, `references` (traceability), and `warnings` (unattributed elements,
detachments, ambiguous matches — see `specs/SLICE_1K.md`).

### ValidationFlag

`slice_id`, `field`, `message`, `severity` — the mechanism behind every "missing X" warning
in the system.

### GraphicControlMeasure

`name`, `type`, `present`, `notes` — phase lines, objectives, checkpoints, axis of advance.

## Doctrine reference data (not user data — static, checked-in)

Lives in `taskorg/doctrine/unit_templates.py` and `common_capabilities.py`. Keyed by
`company_type` string (e.g. `infantry_rifle_company`, `infantry_battalion_hhc`,
`armor_company`). Each template carries its own citation. This is reference data, not
something derived from a user's BN order — see `goals.md` G-1.

## Anticipated future entities (not yet designed)

- Situation paragraph output (AO/AI/AInf, enemy/friendly situation, OAKOC, weather, civil
  considerations)
- Threat Assessment output (composition/strength, WFF analysis, HVT/HPTL, threat COA)
- Blue Plan output (mission/intent nesting, COA statement, scheme of maneuver, sketches)
- Warning Order output (distilled from the above three — see ADR-003)
- Rubric compliance result
- Final assembled document

None of these should be designed speculatively ahead of building the agent that needs them
— premature schema design here risks the same problem `non-goals.md` warns against
elsewhere: a field that exists but is never validated is worse than no field.
