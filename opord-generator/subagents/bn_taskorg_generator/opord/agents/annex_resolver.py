"""Slice 1F -- follow a cross-reference into the annex it names.

An operations order answers whole paragraphs with a pointer. The real
Tomahawk Strike order's Paragraph 4 reads, in full:

    4. (U) Sustainment.
    (U)Refer to Annex F (Sustainment).

The annex is in the same document. Detecting the pointer and warning
about it -- which the agents already did -- leaves the student to go
find it themselves. Following it is the point of this slice.

HOW ANNEX PAGES IDENTIFY THEMSELVES: each carries a header naming its
place in the chain, e.g. "TAB C (Civil Considerations) to Appendix 1
(Intelligence Estimate) to Annex B (Intelligence)". So a page can be
indexed under every level it belongs to, and a reference to any level
finds it.

WHAT THIS DOES NOT DO: it does not merge annex content into the
paragraph as though the order had stated it there. Resolved content is
returned separately, with the pages it came from, so the citation stays
honest -- a fact from page 47 is cited to page 47, not to Paragraph 4.
"""

from __future__ import annotations

import re
from typing import Dict, List, Optional, Tuple

# "Annex F", "Tab C", "Appendix 1", "Exhibit 3" -- the levels an order
# uses to point at its own content.
_LEVEL = r"(ANNEX|TAB|APPENDIX|EXHIBIT)\s+([A-Z]|\d{1,2})\b"
# Capture the whole pointer up to the sentence end, because a reference
# names a chain -- "Tab C ... to Appendix 1 ... to Annex B" -- and
# stopping at the first level loses the fallbacks.
_REFERENCE_RE = re.compile(r"(?:refer to|see)\s+([^.\n]{0,200})", re.IGNORECASE)
_LEVEL_RE = re.compile(_LEVEL, re.IGNORECASE)

# How many lines at the top of a page count as its header.
_HEADER_LINES = 3


def _key(level: str, ident: str) -> str:
    return f"{level.upper()} {ident.upper()}"


def _is_header_line(line: str) -> bool:
    """A page header names its own place in the chain. Prose that merely
    mentions an annex does not.

    Without this, Paragraph 4's own text -- "Refer to Annex F
    (Sustainment)" -- indexed page 17 as if it were Annex F, and the
    paragraph then resolved to itself.
    """
    s = line.strip()
    if re.search(r"\b(refer to|see)\b", s, re.IGNORECASE):
        return False
    if re.match(r"^(ANNEX|TAB|APPENDIX|EXHIBIT)\s", s, re.IGNORECASE):
        return True
    return bool(re.search(r"\)\s*to\s+(ANNEX|TAB|APPENDIX)\s", s, re.IGNORECASE))


def index_annexes(pages: Dict[int, str]) -> Dict[str, List[int]]:
    """Map each annex/tab/appendix to the pages that belong to it."""
    index: Dict[str, List[int]] = {}
    for n in sorted(pages):
        for line in (pages[n] or "").splitlines()[:_HEADER_LINES]:
            if not _is_header_line(line):
                continue
            for level, ident in _LEVEL_RE.findall(line):
                pages_for = index.setdefault(_key(level, ident), [])
                if n not in pages_for:
                    pages_for.append(n)
    return index


def references_in(text: str) -> List[str]:
    """The annex references a passage points at, most specific first.

    A pointer names a chain -- "Tab C ... to Appendix 1 ... to Annex B".
    The most specific level is the one that actually holds the content,
    so it is tried first; the broader levels are fallbacks.
    """
    out: List[str] = []
    for m in _REFERENCE_RE.finditer(text):
        for level, ident in _LEVEL_RE.findall(m.group(1)):
            key = _key(level, ident)
            if key not in out:
                out.append(key)
    return out


def resolve(
    text: str,
    pages: Dict[int, str],
    exclude_pages: Optional[List[int]] = None,
    max_pages: int = 4,
) -> Optional[Tuple[str, List[int], str]]:
    """Follow the first resolvable reference in `text`.

    Returns (content, source pages, the reference followed), or None
    when nothing in the document answers to it. `exclude_pages` keeps a
    paragraph from resolving to the page it was itself read from.
    """
    index = index_annexes(pages)
    skip = set(exclude_pages or [])

    for ref in references_in(text):
        found = [n for n in index.get(ref, []) if n not in skip]
        if not found:
            continue
        taken = found[:max_pages]
        body = "\n\n".join(_page_body(pages[n]) for n in taken).strip()
        if body:
            return body, taken, ref
    return None


def _page_body(page_text: str) -> str:
    """A page's content without its header line or classification banner."""
    lines = (page_text or "").splitlines()
    kept = []
    for i, ln in enumerate(lines):
        s = ln.strip()
        if not s:
            continue
        if re.match(r"^(UNCLASSIFIED|FOR TRAINING ONLY|CUI)\b", s, re.IGNORECASE):
            continue
        if i < _HEADER_LINES and _LEVEL_RE.search(s):
            continue
        if re.fullmatch(r"\d{1,3}", s):
            continue
        kept.append(s)
    return "\n".join(kept)
