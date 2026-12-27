"""Shared extraction helpers for the domain agents.

A battalion order is a labelled document, so every agent does the same
thing: find a heading, capture what follows up to the next heading, and
remember which page it started on so the section can cite it.

Two behaviours here were learned from the real order rather than
designed up front, and both matter enough to be shared rather than
reimplemented per agent:

- Blocks span page breaks. Cover and Concealment begins on page 7 while
  the rest of its paragraph is on page 6. So capture runs over the
  concatenated text, and reports the page the block STARTED on.
- Classification banners and bare page numbers sit between pages and get
  swallowed by any block that crosses a break. They are furniture.
"""

from __future__ import annotations

import re
from typing import Dict, List, Optional, Tuple

_FURNITURE = re.compile(
    r"^\s*(?:UNCLASSIFIED(?:\s*/\s*FOR TRAINING ONLY)?|FOR TRAINING ONLY|CUI|\d{1,3})\s*$",
    re.IGNORECASE,
)


def strip_page_furniture(text: str) -> str:
    return "\n".join(ln for ln in text.splitlines() if not _FURNITURE.match(ln)).strip()


def joined_pages(pages: Dict[int, str]) -> Tuple[str, List[Tuple[int, int]]]:
    """Concatenate pages, returning the text and (offset, page) markers."""
    joined, offsets = "", []
    for n in sorted(pages):
        offsets.append((len(joined), n))
        joined += pages[n] + "\n"
    return joined, offsets


def page_at(offsets: List[Tuple[int, int]], position: int) -> int:
    page = offsets[0][1] if offsets else 1
    for pos, n in offsets:
        if pos <= position:
            page = n
    return page


def capture(pages: Dict[int, str], start_pattern: str, boundary: str) -> Optional[Tuple[str, int]]:
    """Capture the block introduced by start_pattern, up to the next
    boundary. Returns (body, starting page) or None if not found."""
    joined, offsets = joined_pages(pages)
    m = re.search(start_pattern, joined, re.IGNORECASE | re.MULTILINE)
    if not m:
        return None

    rest = joined[m.end():]
    end = re.search(boundary, rest, re.IGNORECASE | re.MULTILINE)
    body = strip_page_furniture(rest[: end.start()] if end else rest)
    return body, page_at(offsets, m.start())


def cite(page: int) -> str:
    return f"BN OPORD, page {page}"


def _resolved_body(body: str, pages, own_page: int):
    """Follow a cross-reference and append what it points at.

    The annex content is appended rather than merged, and cited to the
    pages it actually came from -- a fact on page 47 is cited to page
    47, not to Paragraph 4, even though Paragraph 4 is what pointed at
    it.
    """
    from .annex_resolver import resolve

    got = resolve(body, pages, exclude_pages=[own_page])
    if not got:
        return body, [], None
    annex_body, source_pages, ref = got
    pages_label = ", ".join(str(x) for x in source_pages)
    banner = f"--- Followed {ref} (pages {pages_label}) ---"
    combined = body.rstrip() + "\n\n" + banner + "\n\n" + annex_body
    return combined, source_pages, ref
