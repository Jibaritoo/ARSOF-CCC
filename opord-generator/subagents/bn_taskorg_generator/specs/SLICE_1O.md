# Slice 1O — Doctrinal Symbol Composition Data (FM 1-02.2)

**Status:** Implemented

## Name / Scope
Encode the military symbol *construction grammar* from FM 1-02.2
(Military Symbols, 23 January 2025, INCL C1) as cited reference data,
so symbols can be composed for any unit rather than looked up from a
fixed picture library.

## The governing principle
Per the SME, the manual is **not an exhaustive catalog**. It is to be
treated "like a mathematical equation where you take the concepts and
limits from the graphics and apply them to the unit and create one for
the unit." Plug and play.

FM 1-02.2 says the same thing in its own words (para 1-20): military
symbol construction "is a logographic writing system like words in
written language," and a user who finds a gap in the construct language
is directed to the Army symbologist rather than left without a symbol.

So a unit whose exact symbol is not illustrated is **composed**, never
reported as nonexistent and never invented freehand.

## Source geometry — why this is a data slice, not a graphics slice
FM 1-02.2 is 296 pages carrying **10,950 raster images and effectively
no vector line/curve geometry** (1 curve, 0 lines across the document).
The symbol artwork is therefore pictures, not extractable shapes. Two
designs are ruled out by that:

- Harvesting the raster symbols as a picture library would cover only
  the illustrated cases — exactly the exhaustive-catalog error the SME
  warned against.
- Generating symbol artwork from a model's impression of military
  symbology would produce something plausible and wrong, which is
  disqualifying for a certification artifact.

What remains, and what this slice builds, is the cited rule table.

## The construction grammar (Table 1-5, FM 1-02.2 p.8)
Five ordered steps, whose worked example in the manual is — usefully —
a 4-23 Infantry battalion, the same battalion as the Tomahawk order:

1. Choose the frame shape (standard identity + physical domain, Table 1-1)
2. Choose the Main function symbol (chapter 2)
3. Choose the sector 1 modifier (capability, e.g. armored/protection)
4. Choose the sector 2 modifier (mobility, e.g. wheeled high mobility)
5. Choose the essential amplifier fields (e.g. B echelon, H and M designators)

## Confirmed vs unconfirmed glyphs
Echelon amplifiers are Field B (para 2-4, Table 2-3, FM 1-02.2 pp.15-17).
The manual's own text yields the glyph for the bar-based echelons, so
those are **Confirmed**:

| Echelon | Glyph | Definition source |
| --- | --- | --- |
| company | `I` | ADP 3-90 |
| battery | `I` | ADP 3-90 (company-size, FA/ADA) |
| troop | `I` | ADP 3-90 (company-size, cavalry) |
| battalion | `II` | ADP 3-90 |
| squadron | `II` | ATP 3-20.96 (cavalry) |
| regiment or group | `III` | FM 1-02.2 Table 2-3 |
| brigade | `X` | ADP 3-90 |
| division | `XX` | ADP 3-90 |
| corps | `XXX` | ADP 3-90 |
| theater army | `XXXX` | JP 3-31 |
| army group | `XXXXX` | APP-06E |
| theater | `XXXXXX` | JP 1 Volume 1 |

The smaller echelons — crew, team, squad, section, platoon, detachment —
use **dot-based amplifiers rendered as images**, so their glyphs are not
text-extractable from the source. Their doctrinal definitions extract
fine; their glyphs do not. **They are recorded with the definition and an
explicitly unconfirmed glyph**, never with a guessed one. This is the
project's Confirmed/Typical rule applied to its own reference data.

## Main function symbols (Field A, Table 2-7) — added 2026-09-24

Table 2-7 runs 16 pages (PDF 42–57). Rows pair a function name with its
icon in the Symbol column (x ≈ 250–375); the Construct Example column
further right shows a fully built symbol and is deliberately ignored.

**Two kinds of main function symbol, and the difference is doctrinal:**

- **Pictorial** — infantry's crossed diagonals, field artillery's filled
  circle, engineer's bridge form. Cropped from the manual at 300 dpi by
  `tools/extract_symbol_icons.py` into `taskorg/doctrine/symbol_assets/`.
  15 extracted and visually verified.
- **Lettered** — drawn as text inside the frame: civil affairs is `CA`,
  military police `MP`, ranger `RGR`. These extract as *text*, which is
  why they returned no image and why the extractor reported them as
  failures on the first run. A renderer must handle both kinds.

The extractor pins the expected page for every entry, so a mis-pairing
fails loudly rather than silently saving the wrong artwork. On the first
run it correctly refused four entries instead of guessing.

The inventory covers the branches appearing in the orders this project
handles, not all of Table 2-7. Per the governing principle that is
correct: an unlisted branch is added from the manual, never improvised.

## Echelon amplifier artwork and the renderer — added 2026-09-24

The echelon ladder has **two kinds of amplifier**, and both are now
sourced:

- **Bar amplifiers** for company and above — `I`, `II`, `III`, `X`,
  `XX`, `XXX`, `XXXX`, `XXXXX`, `XXXXXX`. These are text in the manual,
  so the renderer draws them directly.
- **Dot amplifiers** below company — team, squad, section, platoon.
  These are artwork, cropped from Table 2-3 into `symbol_assets/`.

**crew and detachment have neither**, and that is a finding rather than
an omission. Aligning artwork to row names shows Table 2-3 carries no
amplifier image on their rows: the slashed circle sits on *team*'s line
(y 486.4 against team 486.2, crew 453.2) and the three dots on
*platoon*'s (y 154.1 against platoon 118.2, detachment 161.6). An
earlier pass with a loose tolerance let each claim its neighbour's
artwork — which is how the absence was found. `Echelon.is_renderable`
is False for both, and the renderer refuses rather than inventing one.

### Renderer
`taskorg/generation/symbol_renderer.py` composes a PNG by walking the
Table 1-5 steps. PNG rather than SVG so the output embeds straight into
PPTX, which is what Slice 1J needs.

What is drawn versus placed is deliberate:

| Component | Treatment | Why |
| --- | --- | --- |
| Frame | Drawn | Table 1-1 defines a friendly land unit as a rectangle — a shape stated in words |
| Main function | Placed | Cropped artwork, or in-frame lettering (`CA`, `MP`) |
| Echelon amplifier | Drawn if a bar glyph, placed if dot artwork | Bars are text in the source; dots are not |
| Designation | Drawn | Text amplifier Fields H and M |

The single proportion used is cited: para 2-4, "the height of the
echelon amplifier is one-fourth of the size of the height of the frame."
Frame aspect follows the manual's own Table 2-7 crops (~3:2).

Verified by rendering and visually checking real Tomahawk units: an
infantry battalion (crossed diagonals + `II`), a civil affairs team
(`CA` lettering + the team amplifier), and an engineer squad (bridge
form + single dot).

## Acceptance Criteria
- The echelon table is available as cited data: name, glyph, definition,
  the publication each definition comes from, and whether the glyph was
  confirmed from the source text.
- An echelon whose glyph could not be extracted reports
  `glyph_confirmed=False` and carries no invented glyph.
- Slice 1M's echelon mapping (`I` -> company, `II` -> battalion) is
  derived from this table rather than hardcoded, so the chart reader
  cites doctrine instead of an empirical guess.
- The five construction steps are available in order, each with its
  source citation.
- Composing a symbol for a unit not illustrated in the manual succeeds,
  returning the component choices and their citations — the plug-and-play
  requirement.

## Test Targets
- `I` resolves to company, `II` to battalion, `X` to brigade.
- An echelon with an unextractable glyph is flagged unconfirmed and has
  no glyph value.
- Every confirmed echelon carries a non-empty citation.
- Ambiguous glyph `I` maps to company as the maneuver default, with
  battery and troop reachable as the company-size alternatives.
- The construction steps come back in the manual's order, five of them.
- Composing a symbol returns each chosen component with its citation.

## Dependencies
Slice 1M consumes the echelon table. Otherwise standalone.

## Non-goals
- Rendering artwork. This slice is the grammar and the data; drawing is
  a later slice.
- Reproducing FM 1-02.2's illustrations.

## Implementation
`taskorg/doctrine/symbols.py`

## Tests
`tests/test_symbols.py`
