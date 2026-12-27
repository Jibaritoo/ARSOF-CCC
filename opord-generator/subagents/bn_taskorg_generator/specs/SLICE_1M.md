# Slice 1M — Org Chart Reading (Coordinate Reconstruction)

**Status:** Implemented (draft output; label interleaving in tight containers outstanding)

## Name / Scope
Read a task organization org chart out of a vector PDF by reconstructing
it from text coordinates, rather than by interpreting the drawing as an
image. Produces a **draft transcription for human review**, not a
finished task organization.

This is the step that closes the upload-to-output loop: today a real
OPORD PDF ingests its prose (Slice 1A) but yields no task org, because
the task org is drawn as a chart. See `SLICE_1A.md`.

## Why this is not an image problem
Verified against `A4 OPORD_Tomohawk_Strike_DATED.pdf`, Annex A Exhibit 1
(page 19). The chart's content is text with coordinates:

- **Echelon markers are text glyphs.** `II` (two adjacent `I` chars,
  size 14.0) sits above `4-23 IN (S)`; five single `I` chars at size
  14.0 sit above `HHC/4-23`, `A/4-23`, `B/4-23`, `C/4-23`,
  `FWD SPT FSC`.
- **Unit designations are text**, positioned below their marker.
- **Branch is carried by the designation, not only by the icon**
  (`4-23 IN (S)`, `MRTRS`, `SCOUTS`, `CA 251`). So no symbol library
  and no icon classification is required to *read* a chart. A symbol
  library is a generation concern.

## The counter-example that shapes the design
The SME ruled (2026-09-06) that `CA Team 251: ATT to A/4-23` is correct.
On the chart, `CA 251`'s text sits in the **leftmost x-column**, among
HHC's organic elements (`MRTRS`, `SCOUTS`, `SNIPERS`, `MED`). Naive
x-column clustering therefore attributes it to HHC — confidently and
wrongly.

**Consequence, and the core rule of this slice: column position is
evidence, not proof.** Hierarchy proposals are emitted as proposals
requiring confirmation, never as settled facts. A reader that asserts
attribution silently is worse than no reader at all, because it
launders a geometric guess into something that reads like the order.

## Acceptance Criteria
- Given a chart page, elements are extracted with their designation,
  echelon (where determinable), and page coordinates.
- **Echelon is read from marker glyphs**: a run of horizontally
  adjacent same-size `I` characters above a designation. One → company,
  two → battalion, three → regiment.
- **A marker cluster that does not classify cleanly is flagged, not
  guessed.** The cluster above `SNIPERS` on page 19 mixes glyph sizes
  (3.5 and 12.0) and must surface as an unresolved marker rather than
  being forced into an echelon.
- An element with no detectable marker is still extracted, with echelon
  left unset — never defaulted.
- Hierarchy is emitted as **proposals with their evidence** (which
  column, which parent), each explicitly marked as requiring
  verification. `CA 251` is the standing regression case: the reader
  may propose HHC, but must not state it as fact.
- Output is a **draft transcription** in the format
  `extract_bn_order()` already parses, so a human can review, correct,
  and feed it straight back into the existing pipeline.
- The draft is clearly labelled as machine-proposed and unverified, in
  the same spirit as the existing human transcription's header.

## Test Targets
- A run of two adjacent same-size `I` glyphs is read as battalion; one
  as company; three as regiment.
- Glyphs of differing sizes in one cluster do not combine into an
  echelon; they produce an unresolved-marker flag.
- Non-adjacent `I` glyphs (different columns) are not merged into a
  single marker.
- A designation containing the letter `I` (e.g. `4-23 IN (S)`) is not
  mistaken for an echelon marker — markers are distinguished by being a
  standalone run, not by character alone.
- Elements are paired with the marker above them, not an arbitrary
  nearest one.
- Every hierarchy proposal carries an explicit verification flag.
- The emitted draft transcription round-trips: feeding it to
  `extract_bn_order()` yields parseable units.

## Dependencies
Slice 1A (PDF text extraction). Independent of 1G/1H.

## Status against the real chart (2026-09-08)

Run against Annex A Exhibit 1 (page 19) of the real Tomahawk Strike order.

**Working:**
- All five company markers and the battalion marker are read correctly:
  `4-23 IN (S)` battalion; `HHC/4-23`, `A/4-23`, `B/4-23`, `C/4-23`,
  `FWD SPT FSC` company.
- The ambiguous cluster above `SNIPERS` is correctly flagged unresolved
  ("marker glyphs disagree on size: [3.5, 12.0]") rather than typed.
- Real chart content is recovered and column-grouped: `MRTRS`, `SCOUTS`,
  `SNIPERS`, `HQ`, `3x PLT`, `MED`, `12 EN`, `JTAC`, `PSYOP- 6x PAX`,
  `COMCAM- 1x PAX`, `Interpreter- 1x PAX`, `NCSF`, `Mounted`, `OPCON`,
  `M119 105mm Howitzer`, `CAS- 1x sortie (F-15E)`.

### After box detection (2026-09-08)
Reading now goes through `read_chart()`, driven by the chart's own rects.
33 elements, down from ~60 noisy ones, and the earlier defect class is
resolved:

- Multi-line labels are one element — `CA 251`, `NCSF Mounted OPCON`,
  `FWD SPT FSC` all read correctly.
- Headings are no longer emitted as units, and no longer absorbed into a
  neighbouring unit's label.
- **Relationship is now recovered** from container headings: each
  company's attached elements come out `relationship="attached"`, while
  its organic elements (`HQ`, `3x PLT`, `MED`, `MRTRS`, `SCOUTS`,
  `SNIPERS`) correctly do not.
- Captions, banners, list numbers and marker glyphs no longer appear as
  units.

**One defect remains: labels of tightly-packed adjacent boxes still
interleave** — `1/A HQ E 12 EN` and `1A20 PSYOP- 6x` each mix two boxes'
text. Every word is assigned to exactly one box, so this is not
double-claiming; it is that inside the group containers the boxes sit
close enough that a word's nearest box is sometimes not its own. The
likely fix is to use the chart's 80 connector lines to bound each box's
label region, rather than distance alone.

Hierarchy attribution is still proposed from column position and still
carries a verification flag. Containment did not resolve `CA 251`: it
places it in the leftmost column while the SME ruled it attached to
A/4-23. That the counter-example survives box detection is a result, not
a bug — it confirms the chart's geometry genuinely underdetermines
attribution, and that the verification flag is load-bearing rather than
defensive.

This slice remains what its output says it is: a draft that saves most of
the transcription typing and must be reviewed line by line.

## Box detection (added 2026-09-08)

Measured on page 19: the chart is drawn with real rectangles, and their
geometry is regular enough to read structurally rather than by proximity.

- **46 unit boxes** at ~42.6 x 29.4 pt — one per unit symbol frame.
- Each box's **echelon marker** is a standalone `I` run centred *above*
  it; each box's **label** sits immediately to its *right*, within the
  box's vertical band (`A/4-23` at x=213.1 against a box ending at
  x=209.4).
- **Four group containers** at ~111 x 192 pt, one per company column,
  each holding an "Attached" heading plus the boxes it scopes.

### Headings describe units; they are not units
Per the SME: text like "Attached" or "DIRECT SUPPORT ASSETS:" describes
the units grouped under it and is never itself a unit. This is where
**relationship** actually lives — an echelon marker gives an element's
size, never whether it is organic, attached, DS or GS. A unit box inside
an "Attached" container is attached; a box outside any container, in a
company's column, is organic to that company.

So headings are read as relationship descriptors scoping their contents,
neither filtered away as noise nor emitted as units.

### Acceptance criteria for box-driven reading
- A rect of unit-symbol size yields exactly one element, whichever way
  its label wraps — this is what fixes `CA` / `251` and
  `NCSF` / `Mounted` / `OPCON` splitting.
- An element's label is the text to the right of its box, not the
  nearest text by column.
- A heading inside a container sets the `relationship` of the boxes in
  that container and is never emitted as an element.
- Text belonging to no box and no container (captions, list numbers) is
  not emitted as an element.
- `CA 251` remains flagged for verification. Containment still places it
  in the leftmost column while the SME ruled it attached to A/4-23, so
  geometry proposes and the human disposes — the counter-example
  validates the verification flag rather than breaking the design.

## Non-goals
- Icon/branch classification from the drawing (not needed; see above).
- Reading raster/scanned charts.
- Asserting a final task organization without human confirmation.

## Implementation
`taskorg/ingestion/org_chart.py`

## Tests
`tests/test_org_chart.py`
