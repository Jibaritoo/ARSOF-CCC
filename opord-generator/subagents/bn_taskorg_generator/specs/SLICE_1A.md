# Slice 1A — Receive BN Order (Text + PDF)

**Status:** Implemented

## Name / Scope
Receive battalion order, read and dissect. Accepts plain text (`.txt`,
`.md`) and PDF (`.pdf`) — the format real orders are actually
distributed in.

## Acceptance Criteria
- BN order is read.
- Missing information is identified.
- BN task org line (organic) is present is confirmed, or flagged if absent.
- A PDF order is read by extracting its text, page by page, in document
  order. The loader's return type stays `str` of raw text, so nothing
  downstream changes.
- **A PDF whose pages yield no extractable text is refused with a clear
  message**, not returned as an empty string. An empty string would
  flow downstream and produce a confidently empty task org — the silent-
  drop failure mode this project exists to prevent. Scanned/image-only
  PDFs are the realistic cause; OCR is not implemented.
- An unsupported extension is refused by name rather than being read as
  text and producing garbage.

## Verified against the real order
`A4 OPORD_Tomohawk_Strike_DATED.pdf` (54 pages) extracts cleanly with
`pdfplumber` — it is a vector PDF exported from Office, not a scan.
Paragraph 1 states "Task Organization: Refer to Annex A (Task
Organization)", and Annex A's Exhibit 1 is an org chart whose unit
designations and echelon markers (`II` for battalion, `I` for company)
are real text glyphs carrying x/y coordinates, not pixels.

Consequence: extracting a PDF's text is necessary but **not sufficient**
to populate a task organization. `extract_bn_order()` expects headed
`Organic:` / `Attached:` blocks; an org chart's text arrives as
spatially-positioned fragments instead. Reconstructing hierarchy from
those coordinates is a separate, not-yet-built step. Until it exists,
ingesting a real OPORD PDF yields the order's prose but an empty task
org — which must surface as a validation flag, never as a silently
empty result.

## Test Targets
- Validate BN order contains all required information.
- Flag missing elements.
- A text file loads unchanged (existing behavior preserved).
- A PDF's text is extracted and concatenated across pages.
- A PDF with no extractable text raises a clear, catchable error naming
  the likely cause (scanned/image-only) rather than returning "".
- An unsupported extension raises a clear, catchable error naming the
  extension and the supported ones.

## Dependencies
None — this is the entry point of the Task Organization module.

## Implementation
- `taskorg/ingestion/loader.py` — reads raw order text from disk
  (`load_order_text`, `UnreadableOrderError`, `SUPPORTED_SUFFIXES`)
- `taskorg/ingestion/extractor.py` — parses raw text into a `BNOrder`
- `taskorg/analysis/validator.py` — `validate_bn_order()` checks completeness

## Tests
`tests/test_validator.py`, `tests/test_loader.py`
