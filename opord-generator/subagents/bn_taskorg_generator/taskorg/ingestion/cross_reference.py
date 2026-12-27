"""Slice 1N -- corroborate chart elements against the rest of the order.

The chart is one page; the order is fifty-four. Whatever the prose says
about an element outweighs the chart's geometry, and whatever the prose
never says is a finding in its own right.

THE DISTINCTION THIS MODULE EXISTS TO KEEP: co-occurrence is not a
command relationship.

"NCSF team from BN Scouts, FPOL with A/4-23" says an element conducts a
forward passage of lines with A Company. That is a tactical event, not a
statement that it is task-organized under A Company. Collapsing the two
would manufacture a task organization the order never stated -- the same
class of error as laundering a geometric guess into a fact. So a mention
beside a company designation is evidence for a human to weigh, and only
an explicit task-organization verb is treated as a stated relationship.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, List, Sequence

from .org_chart import ChartElement

# Explicit task-organization verbs. DS/GS are support relationships
# rather than command relationships, but both are stated task-org facts,
# which is what this module is looking for.
_RELATIONSHIP_VERBS = ("OPCON", "TACON", "ADCON", "ATTACHED", "ATT", "DET", "DS", "GS")

# A unit designation as written in this order: A/4-23, HHC/4-23, 1-23 IN,
# 3/1/A.
_UNIT_RE = r"(?:[A-Z]{1,4}/[0-9][0-9\-/]*|[0-9]+-[0-9]+(?:\s+[A-Z]{2,3})?|[0-9]+/[0-9/A-Z]+)"

_RELATIONSHIP_RE = re.compile(
    rf"\b(?P<verb>{'|'.join(_RELATIONSHIP_VERBS)})\b\s*(?:to|from|with)?\s*(?P<unit>{_UNIT_RE})",
    re.IGNORECASE,
)

# Words that carry no identifying power on their own. Searching 54 pages
# for "HQ" or "MED" returns noise, not evidence.
_GENERIC_TOKENS = {
    "HQ", "HQS", "MED", "PLT", "PAX", "ATTACHED", "ATT", "MOUNTED",
    "OPCON", "TACON", "ADCON", "DS", "GS", "TEAM", "SQUAD", "SECTION",
    "X", "EN",
}


@dataclass
class Mention:
    page: int
    line: str


@dataclass
class StatedRelationship:
    verb: str
    unit: str
    page: int
    line: str


@dataclass
class Corroboration:
    designation: str
    search_terms: List[str]
    status: str  # relationship_stated | mentioned_only | absent | not_searchable
    mentions: List[Mention] = field(default_factory=list)
    stated_relationships: List[StatedRelationship] = field(default_factory=list)


def _search_terms(designation: str) -> List[str]:
    """Terms distinctive enough to search a whole order for.

    The full phrase first, then individual tokens that identify
    something: anything containing a digit, or an all-caps acronym of
    four or more letters (NCSF, PSYOP, COMCAM, JTAC, MRTRS).
    """
    text = designation.strip()
    terms: List[str] = []

    # Chart labels carry trailing punctuation ("PSYOP-", "ASSETS:").
    # Leaving it on the search term makes it miss the plain word in
    # prose -- "PSYOP-" never matches "PSYOP".
    tokens = [re.sub(r"^[^A-Za-z0-9]+|[^A-Za-z0-9]+$", "", t) for t in re.split(r"\s+", text)]
    tokens = [t for t in tokens if t]

    distinctive = [
        t for t in tokens
        if t.upper() not in _GENERIC_TOKENS
        and (re.search(r"\d", t) or (t.isupper() and len(t) >= 4))
    ]
    if not distinctive:
        return []

    if len(tokens) > 1:
        terms.append(" ".join(tokens))
    terms.extend(t for t in distinctive if t not in terms)

    # A designation like "HHC/4-23" is written in prose as plain "HHC".
    # Search the alphabetic prefix too, when it's long enough to be
    # specific (three or more letters -- "A" from "A/4-23" is not).
    for t in list(terms):
        prefix = t.split("/")[0]
        if prefix != t and prefix.isalpha() and len(prefix) >= 3 and prefix.upper() not in _GENERIC_TOKENS:
            if prefix not in terms:
                terms.append(prefix)
    return terms


def _find(term: str, line: str) -> bool:
    """Word-boundary match.

    Plain substring matching produces real false positives in this
    order: 'CA' inside 'CAS' and 'CCA', and '251' inside the date-time
    group '251000RJUN202X'. The trailing boundary is what excludes both.
    """
    return re.search(rf"(?<![A-Za-z0-9]){re.escape(term)}(?![A-Za-z0-9])", line, re.IGNORECASE) is not None


def cross_reference(
    elements: Sequence[ChartElement],
    pages: Dict[int, str],
    chart_page: int = None,
) -> List[Corroboration]:
    """Search the order's prose for each chart element.

    `pages` maps page number to that page's text. `chart_page` is
    excluded so that "mentioned only on the chart" reports as absent
    rather than as corroboration of itself.
    """
    searchable_pages = {p: t for p, t in pages.items() if p != chart_page}
    results: List[Corroboration] = []

    for el in elements:
        terms = _search_terms(el.designation)
        if not terms:
            results.append(
                Corroboration(designation=el.designation, search_terms=[], status="not_searchable")
            )
            continue

        mentions: List[Mention] = []
        stated: List[StatedRelationship] = []

        for page in sorted(searchable_pages):
            for line in (searchable_pages[page] or "").splitlines():
                if not any(_find(t, line) for t in terms):
                    continue
                mentions.append(Mention(page=page, line=line.strip()))
                for m in _RELATIONSHIP_RE.finditer(line):
                    stated.append(
                        StatedRelationship(
                            verb=m.group("verb"),
                            unit=m.group("unit").strip(),
                            page=page,
                            line=line.strip(),
                        )
                    )

        if stated:
            status = "relationship_stated"
        elif mentions:
            status = "mentioned_only"
        else:
            status = "absent"

        results.append(
            Corroboration(
                designation=el.designation,
                search_terms=terms,
                status=status,
                mentions=mentions,
                stated_relationships=stated,
            )
        )

    return results
