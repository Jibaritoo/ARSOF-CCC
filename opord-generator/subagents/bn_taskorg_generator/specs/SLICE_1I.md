# Slice 1I — Generate Company Task Organization (Text)

**Status:** Implemented

## Name / Scope
After BN order (text + graphics) is read and analyzed, generate a
company-level task organization in text.

## Acceptance Criteria
- Company order outlines organic, attached, detached, direct support,
  and general support assets.
- Each element is referenced back to the BN order.

## Test Targets
- Validate doctrinal correctness.
- Validate proper referencing.
- Validate completeness of company task organization.

## Dependencies
Slices 1A, 1B, 1C, 1D, 1E (needs a fully validated `BNOrder`).

## Implementation
`taskorg/generation/text_generator.py` — `generate_company_task_org()`,
`render_task_org_markdown()`

## Tests
`tests/test_text_generator.py`

## Note
This is the full battalion-wide dump (no scoping to a single
requesting company, no doctrinal subordinate structure). For the
scoped, "this is what I need to know as Company A" view, see Slice 1K.
