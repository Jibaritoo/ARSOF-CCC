# BN Order → Company Task Organization Generator

Receive a battalion order (text + graphics), validate its
completeness, and assemble a personalized company-level task
organization — including doctrinal subordinate structure and major
capabilities — in both text (Markdown) and PowerPoint.

This is one module (Task Organization) within the larger Company
Operations Order Generator. Slice IDs here are all `1A`–`1L`
accordingly.

## Why it's built this way

The pipeline has three layers, in this order: **ingest** the order →
consult **static reference/doctrine knowledge** → **assemble** the
final output for the requesting company. Each slice lives in its own
file so the mapping to `specs/` stays 1:1:

```
taskorg/
  models.py              Shared data contracts (BNOrder, Unit, CompanyTaskOrg, ...)

  # INGESTION -- reading the order, whatever section it's in
  ingestion/
    loader.py             Read input file from disk
    extractor.py           Slices 1A/1B/1C/1D/1E/1H — parse raw text into BNOrder
  analysis/
    validator.py            Slice 1A — core completeness check
    attached.py              Slice 1B — attached units + command relationship
    detached.py               Slice 1C — detached units
    support_assets.py          Slice 1D — direct + general support, independently
    graphics.py                  Slice 1E — control measures
  (Slice 1F, annex/appendix ingestion, is blocked — see specs/SLICE_1F.md)

  # REFERENCE / DOCTRINE KNOWLEDGE -- static, not extracted from any order
  doctrine/
    unit_templates.py       Slice 1G — org-chart data (5 doctrine-sourced templates)
    common_capabilities.py    Slice 1H — "typical capability" knowledge by unit type

  # ASSEMBLY -- build the final output, last in the pipeline
  generation/
    text_generator.py       Slice 1I — company task org (Markdown), full BN dump
    pptx_generator.py        Slice 1J — company task org (PowerPoint)
    personalize.py             Slice 1K — scoped to one requesting company, with
                                 doctrinal structure + confirmed/typical capabilities

  cli.py                  Thin CLI wrapper around all of the above

  (Slice 1L is reserved — see specs/SLICE_1L.md)
```

**Why this matters for your endstate:** every function above is a
plain Python function that takes and returns a Pydantic model — none
of it knows it's being run from a command line. When you're ready to
turn this into an application, you add a `web/` or `api/` layer
(e.g. FastAPI) that imports these same functions and serializes the
same models over HTTP. The CLI stays as-is or gets deprecated; the
actual task-org logic never has to be rewritten.

**Ingestion seam:** `ingestion/extractor.py` currently uses simple
regex/keyword matching so the pipeline runs end-to-end today. It's the
one piece that's a known placeholder — swap it for an LLM-based
extraction call when you're ready, as long as it still returns a
`BNOrder`, nothing else changes.

## Test page (all drafts at once)

```bash
pip install -r requirements.txt
python -m taskorg.cli web
```

Open http://127.0.0.1:8765, choose the battalion order, type your company
and you get a zip: the order (Word and Markdown), WARNO, rubric check and
the seven required graphics as editable PowerPoint drafts. Read
`READ_FIRST.txt` in the zip first. See `specs/SLICE_9_PACKAGE.md`.

## Setup

```bash
cd bn_taskorg_generator
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

### Guided walkthrough (Slice 1L) — start here

No flags, no paths to remember. It tells you where to put your order,
then has you pick your company and doctrine template from numbered
menus built from the order itself. You get the draft company order, the
warning order, the rubric check and the task organization:

```bash
python -m taskorg.cli start
```

Drop an order into the folder it names (`data/uploads/`, which is
git-ignored — real orders are training material and shouldn't be
committed), then choose from the menus.

**Accepts `.pdf`, `.txt`, `.md`.** PDFs are read directly — the real
Tomahawk Strike order extracts to 2,113 lines of text.

**What PDF ingestion does not yet give you:** a task organization. A
real order states its task org in Annex A, usually as an org chart. The
chart's text *does* extract — unit designations and echelon markers
(`II` battalion, `I` company) come through as real glyphs with
coordinates — but as spatially-positioned fragments, not the headed
`Organic:` / `Attached:` blocks the extractor parses. Reconstructing
hierarchy from those coordinates is only a draft (Slice 1M). So put a
`.txt` transcription of the chart in the same folder as the PDF
(`data/tomahawk_strike_bn_order.txt` shows the format). `start` offers
it when the PDF has no readable task organization. You can also skip it,
and that section is left blank for you to fill in.

### Direct invocation

Run the full pipeline against the included fictional sample order.
You'll be prompted for which company you are (Slice 1K) if you don't
pass `--company`:

```bash
python -m taskorg.cli run data/sample_bn_order.txt --outdir out/
```

This will:
1. Ingest and extract the BN order (Slices 1A/1E)
2. Validate it and print any gaps (Slices 1A/1B/1C/1D/1E)
3. Assemble your company's personalized task org, consulting doctrine
   (Slice 1G) and capability knowledge (Slice 1H)
4. Generate `out/company_taskorg.md` (Slice 1I) and
   `out/company_taskorg.pptx` (Slice 1J)

Or run each stage individually:

```bash
python -m taskorg.cli ingest data/sample_bn_order.txt --out order.json
python -m taskorg.cli validate order.json
python -m taskorg.cli generate-text order.json --company "A/1-23 IN" --out taskorg.md
python -m taskorg.cli generate-pptx order.json --company "A/1-23 IN" --out taskorg.pptx
```

## Doctrine reference data (Slice 1G)

Platoon/squad structure isn't extracted from the BN order — real
orders only state *changes* to task organization, not baseline
internal structure. `taskorg/doctrine/unit_templates.py` is a static,
checked-in reference built from Chapter 1, Section II of:
- ATP 3-21.10, *Infantry Rifle Company* (standard/IBCT) → `infantry_rifle_company`
- ATP 3-21.11, *SBCT Infantry Rifle Company* (Stryker) → `sbct_infantry_rifle_company`
- ATP 3-21.20, *Infantry Battalion* (HHC structure) → `infantry_battalion_hhc`
- ATP 3-90.1, *Armor and Mechanized Infantry Company Team* → `armor_company`, `mechanized_infantry_company`

Pass `--company-type <name>` to select a variant; default is
`infantry_rifle_company`. An HHC-designated company always gets the
HHC template automatically, regardless of what's passed. Assumes 100%
strength — structure only, no personnel/equipment counts.

## Capabilities: confirmed vs. typical (Slice 1H)

Two deliberately separate fields on every `Unit`:
- `capabilities` — **confirmed**. Only what the BN order actually
  states (e.g. a trailing `(MICLIC)` note). Never guessed.
- `typical_capabilities` — **common knowledge**. What a unit of this
  general type usually brings (e.g. an attached engineer squad
  typically brings breaching/demolition equipment), from general Army
  knowledge rather than a specific cited source. Always rendered
  separately and labeled as unconfirmed — never merged into
  `capabilities`.

## Tests

Test files map directly to the "Test Targets" in each slice:

```bash
pytest
```

## Next slices to build out here

- Replace the placeholder extractor with real LLM-based extraction
  (`ingestion/extractor.py`).
- Add PDF/DOCX ingestion (`ingestion/loader.py`).
- Build the actual doctrinal task-org graphic in `pptx_generator.py`
  (box-and-line chart, unit symbols) instead of the placeholder table —
  see `specs/SLICE_1J.md` and `/mnt/skills/public/pptx/SKILL.md`.
- If BN-order retrieval (email, shared drive, TAK, etc.) needs its own
  logic ahead of Slice 1A, add it as an earlier ingestion module — the
  contract it needs to hand off is just "raw text in" to `loader.py`.
- Slice 1F (annex/appendix ingestion) is blocked on an open design
  decision — see `specs/SLICE_1F.md`.
- Slice 1L is reserved for whatever comes next — see `specs/SLICE_1L.md`.
