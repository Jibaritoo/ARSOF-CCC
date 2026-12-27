"""Load raw BN order input from disk (Slice 1A).

Returns a plain `str` of raw text regardless of source format, so
everything downstream (extractor, analysis, generation) depends only on
text and never on how it was obtained.

On PDFs: real orders are distributed as PDF, and the ones that matter
here are vector PDFs exported from Office -- their text extracts
cleanly. Verified against A4 OPORD_Tomohawk_Strike_DATED.pdf (54 pages,
all text-bearing).

Extracting a PDF's text is necessary but NOT sufficient to build a task
organization. A real order's Task Organization typically lives in
Annex A, often rendered as an org chart; its unit designations and
echelon markers are real text glyphs, but they arrive as spatially-
positioned fragments rather than the headed `Organic:` / `Attached:`
blocks `extract_bn_order()` parses. Reconstructing hierarchy from those
coordinates is a separate, not-yet-built step -- see specs/SLICE_1A.md.
"""

from pathlib import Path
from typing import Dict

TEXT_SUFFIXES = (".txt", ".md")
PDF_SUFFIXES = (".pdf",)
SUPPORTED_SUFFIXES = TEXT_SUFFIXES + PDF_SUFFIXES


class UnreadableOrderError(ValueError):
    """Raised when an order file can't be read into usable text.

    Deliberately an error rather than an empty return: an empty string
    parses into a confidently empty BNOrder, which is the silent-drop
    failure mode this project exists to prevent.
    """


def load_order_text(path: str) -> str:
    """Load a BN order as raw text from a .txt, .md, or .pdf file."""
    pages = load_order_pages(path)
    return "\n".join(pages[n] for n in sorted(pages))


def load_order_pages(path: str) -> Dict[int, str]:
    """Load a BN order as {page number: text}, so a citation can name the
    page a fact came from. A text file has no pages and is all page 1."""
    p = Path(path)
    suffix = p.suffix.lower()

    if suffix in TEXT_SUFFIXES:
        return {1: p.read_text(encoding="utf-8")}
    if suffix in PDF_SUFFIXES:
        return _load_pdf_pages(p)

    raise UnreadableOrderError(
        f"Cannot read '{p.name}': {suffix or '(no extension)'} is not a supported order format. "
        f"Supported: {', '.join(SUPPORTED_SUFFIXES)}."
    )


def _load_pdf_pages(p: Path) -> Dict[int, str]:
    try:
        import pdfplumber
    except ImportError as e:  # pragma: no cover - environment problem, not logic
        raise UnreadableOrderError(
            "Reading PDF orders requires pdfplumber. Install it with: pip install -r requirements.txt"
        ) from e

    pages: Dict[int, str] = {}
    with pdfplumber.open(str(p)) as pdf:
        for n, page in enumerate(pdf.pages, 1):
            pages[n] = page.extract_text() or ""

    if not any(t.strip() for t in pages.values()):
        raise UnreadableOrderError(
            f"'{p.name}' has {len(pages)} page(s) but no extractable text. "
            "This usually means it's a scanned or image-only PDF. OCR is not implemented, "
            "so the text would have to be transcribed manually. Refusing rather than "
            "returning an empty order, which would generate a confidently empty task org."
        )

    return pages
