# Slice 1N — Cross-Reference Chart Elements Against Order Prose

**Status:** Implemented

## Name / Scope
Take the elements a chart reader proposed (Slice 1M) and search the rest
of the order's text for corroboration. The chart is one page; the order
is 54. Anything the prose states about an element is stronger evidence
than the chart's geometry, and anything the prose never mentions is a
finding in its own right.

## Why this exists
Slice 1M's hierarchy proposals come from box containment, which
underdetermines attribution — `CA 251` sits in the leftmost column while
the SME ruled it attached to A/4-23. The obvious next move is to stop
guessing from geometry and read what the order actually says.

Verified against the real order (2026-09-08):
- **Corroboration is genuinely available.** Page 40's execution matrix
  contains `NCSF team from BN Scouts, FPOL with A/4-23`.
- **But not for everything.** `CA 251` appears *exactly once in all 54
  pages* — on the chart itself. Annex K (Civil Affairs Operations) is
  marked "(Omitted)". The order simply does not state who CA 251
  answers to.

## The doctrinal distinction this slice must encode
**Co-occurrence is not a command relationship.** `FPOL with A/4-23` says
an element conducts a forward passage of lines with A Company. That is a
tactical statement about an event, not a statement that the element is
attached to, OPCON to, or otherwise task-organized under A Company.

Treating "appears on the same line as A/4-23" as "is attached to A/4-23"
would manufacture a task organization the order never stated — the same
class of error as laundering a geometric guess. So mentions are
classified, not collapsed:

- **`relationship_stated`** — an explicit task-organization verb
  (OPCON / TACON / ADCON / ATT / ATTACHED / DS / GS) ties the element to
  a named unit. This is the only class strong enough to move toward
  Confirmed, and it must carry its page citation.
- **`mentioned_only`** — the element appears in prose, possibly beside a
  company designation, with no stated command relationship. Useful
  context for a human; never an attribution.
- **`absent`** — the element appears nowhere outside the chart.
- **`not_searchable`** — the designation is too generic to search
  without producing noise (`HQ`, `MED`). Reported as such rather than
  searched badly.

## Acceptance Criteria
- The chart's own page is excluded from the search, so "mentioned only
  on the chart" correctly reports as `absent`.
- Matching is word-boundary aware. `CA` must not match `CAS` or `CCA`,
  and `251` must not match the date-time group `251000RJUN202X` — both
  are real false positives present in this order.
- A mention carries its page number and the line it was found on, so a
  human can check it.
- An explicit relationship verb near a named unit yields
  `relationship_stated` with that unit recorded.
- Co-occurrence with a company designation and no relationship verb
  yields `mentioned_only`, never a proposed attribution.
- A designation with no distinctive search term yields `not_searchable`
  rather than a noisy result set.
- `CA 251` against the real order yields `absent`.

## Test Targets
- An element mentioned only on the chart page reports `absent`.
- `CA` does not match `CAS`/`CCA`; `251` does not match `251000RJUN202X`.
- `- 12 EN Squad: OPCON to A/4-23` in prose yields `relationship_stated`
  with unit `A/4-23`.
- `NCSF team from BN Scouts, FPOL with A/4-23` yields `mentioned_only`
  — co-occurrence is not a command relationship.
- A mention records the page number it came from.
- `HQ` and `MED` report `not_searchable`.
- Multi-word designations match on the full phrase when present.

## Result against the real order (2026-09-08)

Run over all 33 chart elements against all 54 pages:

| Status | Count |
| --- | --- |
| `mentioned_only` | 20 |
| `not_searchable` | 10 |
| `absent` | 3 |
| `relationship_stated` | **0** |

**Zero is the headline, and it is correct rather than a matcher defect.**
Searching the whole order for the task-organization verbs directly:
`TACON`, `ADCON`, `ATT to`, `DS to`, `GS to` appear **zero times
anywhere**. `OPCON` appears three times, **all on page 19 — the chart
itself**. Paragraph 1 only says "Refer to Annex A".

So for this order the chart is the *sole* statement of task
organization. Cross-referencing cannot promote anything to Confirmed
because the prose never states a relationship to confirm against. That
is a fact about the document, not a limitation of the reader.

Consequence for Slice 1M: since the chart is the only place a command
relationship is stated, `OPCON` is now lifted out of a box label into
`ChartElement.command_relationship` rather than left buried in the
designation — otherwise the only statement the document contains would
be lost.

Still `absent` after the search-term fixes below: `CA 251`, `JTAC`,
`3A10`. Each appears exactly once in 54 pages, on the chart.

### Search-term defects found by running it
- Chart labels carry trailing punctuation (`PSYOP-`), which never
  matches the plain word in prose. Terms are now stripped.
- A designation like `HHC/4-23` is written in prose as plain `HHC`, so
  the alphabetic prefix is now searched too when it is three or more
  letters. `A` from `A/4-23` is correctly not searched.

Both fixes together moved four elements from `absent` to
`mentioned_only`, cutting false "the order never mentions this" reports
from six to three.

### Margin-clipping edge — FIXED (2026-09-08)
Slice 1M's page-furniture filter dropped everything in a 15pt margin
band, which clipped one column's `OPCON` label at y=525.6 on a 540pt
page. Only two of three NCSF boxes reported a command relationship.

Shrinking the margin was not available: the classification banner sits
at y=526.2, essentially the same line as that label. **Position alone
cannot separate chart content from page furniture here.** The filter is
now content-aware — a word in a margin band is dropped only if it also
reads as furniture (classification markings, "Exhibit", "Annex",
"OPORD", page numbers). The word list can safely include terms as
ordinary as "for" and "only" because it is applied only inside the
margin bands.

All three `OPCON` labels now read, and no furniture leaks into any
designation.

## Dependencies
Slice 1M (chart elements), Slice 1A (PDF text per page).

## Non-goals
- Deciding attribution. This slice supplies evidence; a human decides.
- LLM/doctrinal inference. An element the order never mentions stays
  `absent` — that gap is a finding about the order, not a defect to
  paper over.

## Implementation
`taskorg/ingestion/cross_reference.py`

## Tests
`tests/test_cross_reference.py`
