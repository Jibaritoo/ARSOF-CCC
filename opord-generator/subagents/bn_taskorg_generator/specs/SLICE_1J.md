# Slice 1J — Generate Company Task Organization (PowerPoint)

**Status:** Implemented (placeholder table graphic — real doctrinal
symbols blocked, see Open Items)

## Name / Scope
Convert generated company task organization into a PowerPoint graphic.

## Acceptance Criteria
- Text and graphic align.
- Doctrinally sound.

## Test Targets
- Validate alignment between text and graphic.

## Dependencies
Slice 1I (needs a generated `CompanyTaskOrg` to render).

## Implementation
`taskorg/generation/pptx_generator.py` — `generate_pptx()`

## Tests
`tests/test_pptx_generator.py`

## Open Items — the real upgrade, blocked
Current output is a plain title+table slide, not a doctrinal
box-and-line task-org chart with standard military unit symbols
(branch/echelon symbology). "Doctrinally sound" isn't fully tested yet
because it isn't concrete enough to assert against without a reference.

**Blocking question:** needs a reference source or example — either a
symbol reference (e.g. the unit symbol figures already visible in the
ATP org charts, like Figure 1-1's box/X symbology) or an example of the
desired output format. Not started pending that. Deferred by explicit
user priority (text/HHC fixes came first).

Once unblocked: PPTX should show a box-and-line chart with correct
unit symbols per echelon/branch, not a table, while still passing the
"text and graphic align" criterion above. This replaces the rendering
only, not the underlying data model — Slice 1G/1H's structure and
capability data still feeds the chart.
