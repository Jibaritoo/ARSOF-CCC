"""Slice 1A test targets: loading a BN order off disk.

Real orders arrive as PDFs, so the loader has to handle them -- but it
must refuse anything it can't genuinely read rather than returning an
empty string that would flow downstream and produce a confidently
empty task organization.

The two fixture PDFs in tests/fixtures/ are tiny, generated once, and
committed deliberately: a real PDF file structure is the only honest
way to test a PDF reader, and generating one at test time would mean
adding a PDF-writing dependency the application itself doesn't need.
"""

from pathlib import Path

import pytest

from taskorg.ingestion.loader import UnreadableOrderError, load_order_text

FIXTURES = Path(__file__).parent / "fixtures"
SAMPLE = "1. TASK ORGANIZATION\n\nOrganic: A/1-23 IN\n"


def test_plain_text_order_loads_unchanged(tmp_path):
    f = tmp_path / "order.txt"
    f.write_text(SAMPLE, encoding="utf-8")

    assert load_order_text(str(f)) == SAMPLE


def test_markdown_order_loads(tmp_path):
    f = tmp_path / "order.md"
    f.write_text(SAMPLE, encoding="utf-8")

    assert "TASK ORGANIZATION" in load_order_text(str(f))


def test_pdf_text_is_extracted():
    """A text-bearing PDF must come back as readable text."""
    result = load_order_text(str(FIXTURES / "text_order.pdf"))

    assert "TASK ORGANIZATION" in result
    assert "A/1-23 IN" in result


def test_multi_page_pdf_concatenates_pages_in_document_order():
    result = load_order_text(str(FIXTURES / "text_order.pdf"))

    assert "PAGE TWO MARKER" in result
    assert result.index("TASK ORGANIZATION") < result.index("PAGE TWO MARKER")


def test_pdf_with_no_extractable_text_is_refused_not_returned_empty():
    """A scanned/image-only PDF must raise, never return "". An empty
    string would parse into a confidently empty task org -- exactly the
    silent-drop failure this project exists to prevent."""
    with pytest.raises(UnreadableOrderError) as exc_info:
        load_order_text(str(FIXTURES / "no_text.pdf"))

    message = str(exc_info.value).lower()
    assert "scan" in message or "image" in message


def test_unsupported_extension_is_refused_by_name(tmp_path):
    f = tmp_path / "order.docx"
    f.write_bytes(b"not really a docx")

    with pytest.raises(UnreadableOrderError) as exc_info:
        load_order_text(str(f))

    assert ".docx" in str(exc_info.value)


def test_missing_file_raises_something_catchable(tmp_path):
    with pytest.raises((UnreadableOrderError, FileNotFoundError)):
        load_order_text(str(tmp_path / "nope.txt"))
