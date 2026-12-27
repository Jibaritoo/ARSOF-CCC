"""Slice 1M -- read a task organization org chart from a vector PDF.

Not an image problem. In the orders that matter here the chart is drawn
in Office and exported to PDF, so its content survives as text with
coordinates: echelon markers are `I` glyphs, unit designations are
words, and the hierarchy is expressed by where things sit on the page.
Branch comes from the designation ("4-23 IN (S)", "MRTRS", "CA 251"),
not from the icon -- so reading a chart needs no symbol library.

THE CORE RULE OF THIS MODULE: column position is evidence, not proof.

The SME ruled that `CA Team 251` is attached to A/4-23, yet on the real
chart its text sits in the leftmost column among HHC's organic elements.
Any reader that clusters by x-position will confidently attribute it to
HHC and be wrong. So this module produces *proposals a human confirms*,
never a settled task organization. Asserting attribution silently would
be worse than having no reader at all, because it launders a geometric
guess into something that reads like the order itself.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence

from ..doctrine.symbols import echelon_for_glyph

# A marker glyph run of N adjacent same-size "I" characters resolves
# through the cited FM 1-02.2 Field B table (Slice 1O) rather than a
# hardcoded guess: "I" -> company, "II" -> battalion, "III" -> regiment
# or group. An unrecognised run stays unresolved.
def _echelon_for_run_length(n: int) -> Optional[str]:
    ech = echelon_for_glyph("I" * n)
    return ech.name if ech else None

# What separates a marker from the letter I is not size -- it is being
# STANDALONE. The "I" in "4-23 IN (S)" and the one in the title word
# "STRIKE" are both flanked by letters; a marker has whitespace around
# it. Both were misread as company markers when this module filtered by
# size instead, so the rule is structural, not a tuned threshold.
_NEIGHBOUR_GAP_PT = 2.0

# Below this, a standalone glyph is too small to be a standard echelon
# amplifier. Such glyphs are reported unresolved, never dropped.
_MIN_MARKER_SIZE = 10.0

# Two glyphs belong to the same marker run if they sit on the same line
# and are horizontally adjacent.
_MARKER_ADJACENCY_PT = 3.0
_SAME_LINE_PT = 2.0

# A marker labels the designation directly beneath it, within this
# vertical reach. Beyond it, the marker and the text are unrelated parts
# of the chart.
_MARKER_REACH_PT = 60.0
_COLUMN_TOLERANCE_PT = 45.0


@dataclass
class EchelonMarker:
    x: float
    y: float
    echelon: Optional[str]
    unresolved: bool = False
    note: Optional[str] = None


@dataclass
class ChartElement:
    designation: str
    echelon: Optional[str]
    x: float
    y: float
    # Set from the heading of the container the unit's box sits inside
    # (Slice 1M box detection). A marker gives size, never relationship
    # -- headings are where relationship actually lives.
    relationship: Optional[str] = None
    group_heading: Optional[str] = None
    # OPCON / TACON / ADCON stated inside the box's own label. On the
    # real chart these appear nowhere else in the order, so the chart is
    # the only place a command relationship is stated -- dropping it
    # would lose it entirely.
    command_relationship: Optional[str] = None


@dataclass
class HierarchyProposal:
    child: str
    parent: Optional[str]
    evidence: str
    requires_verification: bool = True


@dataclass
class ChartReading:
    elements: List[ChartElement] = field(default_factory=list)
    proposals: List[HierarchyProposal] = field(default_factory=list)
    unresolved_markers: List[EchelonMarker] = field(default_factory=list)


def detect_echelon_markers(chars: Sequence[dict]) -> List[EchelonMarker]:
    """Group standalone `I` glyphs into echelon markers.

    A marker is a run of horizontally adjacent `I` characters of the
    same size. Run length gives the echelon. A cluster whose glyphs
    disagree on size is returned unresolved rather than forced into an
    echelon -- on the real chart the marker above SNIPERS mixes 3.5pt
    and 12.0pt glyphs and genuinely does not classify.
    """
    candidates = [c for c in chars if c.get("text") == "I" and _is_standalone(c, chars)]
    candidates.sort(key=lambda c: (round(float(c["top"]), 1), float(c["x0"])))

    runs: List[List[dict]] = []
    for c in candidates:
        if runs and _continues_run(runs[-1], c):
            runs[-1].append(c)
        else:
            runs.append([c])

    markers: List[EchelonMarker] = []
    for run in runs:
        sizes = {round(float(c["size"]), 1) for c in run}
        x = min(float(c["x0"]) for c in run)
        y = min(float(c["top"]) for c in run)

        # Glyphs of differing sizes in one cluster are not a legible
        # amplifier. The whole cluster goes unresolved -- including any
        # normally-sized glyph in it, which must not escape and be typed
        # on its own (that labelled a sniper squad a "company").
        if len(sizes) > 1:
            markers.append(
                EchelonMarker(x=x, y=y, echelon=None, unresolved=True,
                              note=f"marker glyphs disagree on size: {sorted(sizes)}")
            )
            continue

        if max(sizes) < _MIN_MARKER_SIZE:
            markers.append(
                EchelonMarker(x=x, y=y, echelon=None, unresolved=True,
                              note=f"{len(run)} undersized glyph(s) at {max(sizes)}pt; echelon not determinable")
            )
            continue

        echelon = _echelon_for_run_length(len(run))
        markers.append(
            EchelonMarker(x=x, y=y, echelon=echelon, unresolved=echelon is None,
                          note=None if echelon else f"unrecognised run of {len(run)} glyphs")
        )

    return markers


def _is_standalone(c: dict, chars: Sequence[dict]) -> bool:
    """True when no non-space glyph sits immediately left or right on
    the same line. This is what distinguishes an echelon amplifier from
    the letter I inside a word.
    """
    top, x0, x1 = float(c["top"]), float(c["x0"]), float(c["x1"])
    for other in chars:
        if other is c or not (other.get("text") or "").strip():
            continue
        # Another 'I' may legitimately flank this one -- that's how a
        # battalion ('II') or regiment ('III') amplifier is drawn.
        if other.get("text") == "I":
            continue
        if abs(float(other["top"]) - top) > _SAME_LINE_PT:
            continue
        # Glyph boxes often overlap slightly, so the gap can be a small
        # negative number -- requiring it to be >= 0 let "IN" and
        # "STRIKE" through as markers.
        if abs(x0 - float(other["x1"])) <= _NEIGHBOUR_GAP_PT:
            return False  # something immediately to the left
        if abs(float(other["x0"]) - x1) <= _NEIGHBOUR_GAP_PT:
            return False  # something immediately to the right
    return True


def _continues_run(run: List[dict], cur: dict) -> bool:
    """Compare against the run's whole extent, not just its last glyph.

    A stretched glyph can span several narrow ones, so a later glyph may
    sit *inside* the run's range rather than after it. Comparing only to
    the last glyph let the SNIPERS cluster's normally-sized `I` break
    away and be typed 'company' on its own.
    """
    rx0 = min(float(g["x0"]) for g in run)
    rx1 = max(float(g["x1"]) for g in run)
    ry = min(float(g["top"]) for g in run)
    if abs(float(cur["top"]) - ry) > _SAME_LINE_PT:
        return False
    overlaps = float(cur["x0"]) <= rx1 + _MARKER_ADJACENCY_PT
    trails = float(cur["x1"]) >= rx0 - _MARKER_ADJACENCY_PT
    return overlaps and trails


def extract_chart_elements(
    chars: Sequence[dict], words: Sequence[dict], page_height: Optional[float] = None
) -> List[ChartElement]:
    """Pair each designation with the echelon marker directly above it.

    A designation with no marker within reach keeps `echelon=None`. It
    is never defaulted -- an unmarked box on a chart is a real thing
    (subordinate elements often carry no amplifier) and guessing an
    echelon for it would invent structure the chart doesn't state.
    """
    markers = [m for m in detect_echelon_markers(chars) if m.echelon]
    elements: List[ChartElement] = []

    claimed: Dict[int, List[dict]] = {}

    usable = _outside_page_furniture(words, page_height)
    # Filter again after grouping: joining adjacent title words can
    # rebuild a caption fragment that each word passed individually.
    for w in _designation_like(_group_same_line_words(_designation_like(usable))):
        x0, y = float(w["x0"]), float(w["top"])
        best = None
        for m in markers:
            above = 0 < (y - m.y) <= _MARKER_REACH_PT
            aligned = abs(m.x - x0) <= _COLUMN_TOLERANCE_PT
            if above and aligned:
                if best is None or (y - m.y) < (y - best.y):
                    best = m
        if best is None:
            elements.append(ChartElement(designation=w["text"], echelon=None, x=x0, y=y))
        else:
            claimed.setdefault(id(best), []).append({**w, "_marker": best})

    # Several text runs under one marker are one box's label split by
    # layout (e.g. "FWD" / "SPT" / "FSC"), not several units. Join them
    # rather than emitting three companies where the chart shows one.
    for parts in claimed.values():
        parts.sort(key=lambda w: (round(float(w["top"]), 1), float(w["x0"])))
        marker = parts[0]["_marker"]
        elements.append(
            ChartElement(
                designation=" ".join(p["text"] for p in parts),
                echelon=marker.echelon,
                x=float(parts[0]["x0"]),
                y=float(parts[0]["top"]),
            )
        )
    return elements


_BANNER_TERMS = ("unclassified", "for training only", "exhibit", "annex", "opord")
_MAX_DESIGNATION_CHARS = 30

# Exhibit captions and classification banners sit in the page margins.
# Position alone cannot separate them from chart content, though: on the
# real page one column's OPCON label sits at y=525.6 and the
# classification banner at y=526.2 -- the same line. A blanket margin
# filter dropped both and lost a stated command relationship, which for
# this order is the ONLY place OPCON is stated. So a margin word is
# dropped only when its content also looks like furniture.
_PAGE_MARGIN_PT = 15.0

# Matched only inside the margin bands, which is what makes it safe to
# include words as ordinary as "for" and "only".
_FURNITURE_WORDS = {
    "unclassified", "classified", "cui", "for", "training", "only",
    "exhibit", "annex", "appendix", "opord", "page", "/",
}


def _is_page_furniture(word: dict) -> bool:
    text = (word.get("text") or "").strip().lower().strip("()[]:,.")
    if not text:
        return True
    return text in _FURNITURE_WORDS


def _outside_page_furniture(words: Sequence[dict], page_height: Optional[float]) -> List[dict]:
    if page_height is None:
        return list(words)
    kept = []
    for w in words:
        top = float(w["top"])
        in_margin = top < _PAGE_MARGIN_PT or top > page_height - _PAGE_MARGIN_PT
        if in_margin and _is_page_furniture(w):
            continue
        kept.append(w)
    return kept


def _designation_like(words: Sequence[dict]) -> List[dict]:
    """Drop page furniture that isn't a unit label.

    Three kinds get in otherwise, all seen on the real chart: the marker
    glyphs themselves (`I`, `II`) read as words; the exhibit caption;
    and the classification banner. None are units, and letting them
    through fabricates entries in the draft.
    """
    kept = []
    for w in words:
        text = (w.get("text") or "").strip()
        if not text:
            continue
        if all(ch in "I " for ch in text):
            continue  # an echelon marker, not a designation
        if len(text) > _MAX_DESIGNATION_CHARS:
            continue  # a caption or sentence
        if any(term in text.lower() for term in _BANNER_TERMS):
            continue
        kept.append(w)
    return kept


def _group_same_line_words(words: Sequence[dict], gap_pt: float = 8.0) -> List[dict]:
    """Join words that sit on one line with a normal word-space between
    them, so a designation like "FWD SPT FSC" or "CA 251" survives as
    one label instead of fragmenting into separate elements.

    Known limitation: labels that wrap across two lines are still split.
    On the real chart "FWD" sits on its own line above "SPT FSC".
    """
    ordered = sorted(words, key=lambda w: (round(float(w["top"]), 1), float(w["x0"])))
    grouped: List[dict] = []
    for w in ordered:
        if grouped:
            prev = grouped[-1]
            same_line = abs(float(prev["top"]) - float(w["top"])) <= _SAME_LINE_PT
            if same_line and 0 <= float(w["x0"]) - float(prev["x1"]) <= gap_pt:
                prev["text"] = f"{prev['text']} {w['text']}"
                prev["x1"] = w["x1"]
                continue
        grouped.append(dict(w))
    return grouped


def propose_hierarchy(elements: Sequence[ChartElement]) -> List[HierarchyProposal]:
    """Propose a parent for each unmarked element from column position.

    Every proposal is flagged `requires_verification`. See this module's
    docstring: `CA 251` is the standing case where column position gives
    the wrong answer, and it is why nothing here is asserted.
    """
    anchors = [e for e in elements if e.echelon == "company"]
    proposals: List[HierarchyProposal] = []

    for e in elements:
        if e.echelon in ("company", "battalion", "regiment"):
            continue
        nearest = min(anchors, key=lambda a: abs(a.x - e.x), default=None)
        if nearest is None:
            proposals.append(
                HierarchyProposal(child=e.designation, parent=None,
                                  evidence="no company-echelon anchor found on this chart")
            )
            continue
        proposals.append(
            HierarchyProposal(
                child=e.designation,
                parent=nearest.designation,
                evidence=(
                    f"shares the x-column of {nearest.designation} "
                    f"(x={e.x:.0f} vs {nearest.x:.0f}); column position only"
                ),
            )
        )
    return proposals


def render_draft_transcription(
    elements: Sequence[ChartElement], proposals: Sequence[HierarchyProposal]
) -> str:
    """Emit a draft in the format `extract_bn_order()` already parses,
    so a human corrects it and feeds it straight back in.

    Deliberately a draft, not an order. The header says so, and every
    proposed attribution is listed for review rather than buried.
    """
    organic = [e.designation for e in elements if e.echelon == "company"]
    battalion = next((e.designation for e in elements if e.echelon == "battalion"), None)

    lines = [
        "MACHINE-PROPOSED DRAFT -- UNVERIFIED, NOT AN ORDER",
        "",
        "Reconstructed from an org chart's text coordinates (Slice 1M). Verify every line.",
        "",
        "What is reliable: ECHELON, read from marker glyphs (I = company, II = battalion).",
        "",
        "What is NOT determined:",
        "  * RELATIONSHIP. A marker gives an element's size, never whether it is organic,",
        "    attached, DS or GS. Everything below is listed as Organic because the draft has",
        "    to parse -- that is a placeholder, not a finding. On the real Tomahawk chart",
        "    'FWD SPT FSC' carries a company marker but is General Support to the battalion.",
        "  * PARENT ATTRIBUTION, which is guessed from column position and is known to be",
        "    wrong in real cases (see 'CA 251' in the Tomahawk order).",
        "",
    ]
    if battalion:
        lines.append(f"{battalion} BATTALION")
        lines.append("")

    lines.append("1. TASK ORGANIZATION")
    lines.append("")
    lines.append(f"Organic: {', '.join(organic) if organic else '(none detected)'}")
    lines.append("")
    lines.append("Attached:")
    for p in proposals:
        if p.parent:
            lines.append(f"- {p.child}: ATT to {p.parent}")
        else:
            lines.append(f"- {p.child}")
    lines.append("")
    lines.append("# PROPOSED ATTRIBUTIONS -- VERIFY EACH")
    for p in proposals:
        lines.append(f"#   {p.child} -> {p.parent or '(unattributed)'}: {p.evidence}")

    return "\n".join(lines) + "\n"


# --- box-driven reading -----------------------------------------------------
#
# Structural, not proximity-based. The chart is drawn with real rects: unit
# symbol frames at a regular small size, and larger containers that group the
# boxes a heading applies to. Reading those directly fixes the whole class of
# defects that line-proximity grouping produced (split labels, headings read as
# units, stray letters).

# Unit symbol frames measured at ~42.6 x 29.4 on the real chart. The range is
# deliberately loose: the same chart also draws a few at 47x34 and 42x31.
_UNIT_BOX_W = (25.0, 65.0)
_UNIT_BOX_H = (18.0, 48.0)

# A container groups boxes under a heading (~111 x 192 on the real chart).
_MIN_CONTAINER_SIDE = 80.0
# Anything approaching the page's own size is the page border, not a group.
_MAX_CONTAINER_FRACTION = 0.9

# A label sits immediately right of its box, within the box's vertical band.
_LABEL_GAP_PT = 45.0
_LABEL_BAND_PT = 8.0
# A marker sits centred above its box.
_MARKER_CENTRE_PT = 18.0
_MARKER_ABOVE_PT = 45.0

_RELATIONSHIP_BY_HEADING = {
    "attached": "attached",
    "detached": "detached",
    "direct support": "direct_support",
    "general support": "general_support",
}


def _side(r, axis: str) -> float:
    return float(r["x1"] - r["x0"]) if axis == "w" else float(r["bottom"] - r["top"])


def detect_unit_boxes(rects: Sequence[dict]) -> List[dict]:
    """Rects the size of a unit symbol frame."""
    return [
        r for r in rects
        if _UNIT_BOX_W[0] <= _side(r, "w") <= _UNIT_BOX_W[1]
        and _UNIT_BOX_H[0] <= _side(r, "h") <= _UNIT_BOX_H[1]
    ]


def detect_group_containers(
    rects: Sequence[dict], page_width: float, page_height: float
) -> List[dict]:
    """Large rects that group boxes under a heading, excluding the page
    border itself."""
    out = []
    for r in rects:
        w, h = _side(r, "w"), _side(r, "h")
        if w < _MIN_CONTAINER_SIDE or h < _MIN_CONTAINER_SIDE:
            continue
        if w >= page_width * _MAX_CONTAINER_FRACTION and h >= page_height * _MAX_CONTAINER_FRACTION:
            continue  # the page border
        out.append(r)
    return out


def _dedupe_boxes(boxes: Sequence[dict], tol: float = 2.0) -> List[dict]:
    """The chart draws some frames twice (fill + outline). One frame is
    one unit, so collapse near-identical rects."""
    kept: List[dict] = []
    for b in boxes:
        if any(
            abs(float(b["x0"]) - float(k["x0"])) <= tol and abs(float(b["top"]) - float(k["top"])) <= tol
            for k in kept
        ):
            continue
        kept.append(b)
    return kept


def _assign_labels(boxes: Sequence[dict], words: Sequence[dict]) -> Dict[int, List[dict]]:
    """Assign each word to at most one box.

    Two rules learned from the real chart. Labels sit either inside the
    frame or immediately right of it -- the chart does both. And a word
    must belong to exactly one box: letting every box claim any word in
    its band merged neighbouring units together ("1/1/A 12 EN" was two).
    """
    assignment: Dict[int, List[dict]] = {}
    for w in words:
        wx0, wx1, wy = float(w["x0"]), float(w["x1"]), float(w["top"])
        best, best_cost = None, None
        for b in boxes:
            in_band = (
                float(b["top"]) - _LABEL_BAND_PT <= wy <= float(b["bottom"]) + _LABEL_BAND_PT
            )
            if not in_band:
                continue
            inside = float(b["x0"]) <= wx0 and wx1 <= float(b["x1"]) + _LABEL_BAND_PT
            gap = wx0 - float(b["x1"])
            if inside:
                cost = 0.0
            elif 0 <= gap <= _LABEL_GAP_PT:
                cost = gap + 1.0
            else:
                continue
            if best_cost is None or cost < best_cost:
                best, best_cost = b, cost
        if best is not None:
            assignment.setdefault(id(best), []).append(w)
    return assignment


def _join_label(parts: Sequence[dict]) -> str:
    """Read order is left-to-right within a line, then top-to-bottom.

    Words on one visual line can differ by a point or two in `top`, so
    banding is needed before sorting: sorting on raw `top` put "CA 251"
    in the wrong order because "251" sat 2pt higher than "CA".
    """
    ordered = sorted(parts, key=lambda w: (round(float(w["top"]) / 6.0), float(w["x0"])))
    return " ".join(w["text"] for w in ordered).strip()


def _marker_for_box(box: dict, markers: Sequence[EchelonMarker]) -> Optional[EchelonMarker]:
    cx = (float(box["x0"]) + float(box["x1"])) / 2
    best = None
    for m in markers:
        if not m.echelon:
            continue
        if abs(m.x - cx) > _MARKER_CENTRE_PT:
            continue
        above = float(box["top"]) - m.y
        if 0 < above <= _MARKER_ABOVE_PT and (best is None or above < float(box["top"]) - best.y):
            best = m
    return best


def _heading_for_container(container: dict, words: Sequence[dict]) -> Optional[str]:
    """The heading describing a container's contents. Per the SME a
    heading describes units and is never a unit itself, so it is read
    here and never emitted as an element."""
    inside = [
        w for w in words
        if float(container["x0"]) <= float(w["x0"]) <= float(container["x1"])
        and float(container["top"]) <= float(w["top"]) <= float(container["bottom"])
    ]
    for w in sorted(inside, key=lambda w: float(w["top"])):
        text = (w["text"] or "").strip().rstrip(":")
        if text.lower() in _RELATIONSHIP_BY_HEADING:
            return text
    return None


def _contains(container: dict, box: dict) -> bool:
    return (
        float(container["x0"]) <= float(box["x0"])
        and float(box["x1"]) <= float(container["x1"])
        and float(container["top"]) <= float(box["top"])
        and float(box["bottom"]) <= float(container["bottom"])
    )


_COMMAND_VERBS = ("OPCON", "TACON", "ADCON")


def _split_command_relationship(label: str):
    """Lift a command relationship out of a box label.

    A label like "NCSF Mounted OPCON" states both what the unit is and
    how it is commanded. On the real order these verbs appear nowhere
    outside the chart, so leaving them buried in the designation would
    lose the only statement of them the document contains.
    """
    tokens = label.split()
    found = next((t for t in tokens if t.upper() in _COMMAND_VERBS), None)
    if not found:
        return None, label
    remaining = " ".join(t for t in tokens if t is not found).strip()
    return found.upper(), remaining or label


def read_chart(
    chars: Sequence[dict],
    words: Sequence[dict],
    rects: Sequence[dict],
    page_width: float,
    page_height: float,
) -> ChartReading:
    """Read a chart structurally: one unit box, one unit.

    Relationship comes from the heading of the container a box sits in,
    never from its echelon marker. Text that belongs to no box is not a
    unit and is not emitted.
    """
    markers = detect_echelon_markers(chars)
    boxes = _dedupe_boxes(detect_unit_boxes(rects))
    containers = detect_group_containers(rects, page_width, page_height)
    usable = _outside_page_furniture(words, page_height)

    # Headings describe the units under them and are never units, so they
    # must also be kept out of the labels -- otherwise "Attached" gets
    # absorbed into a neighbouring box's designation.
    headings_by_container = {
        id(c): _heading_for_container(c, usable) for c in containers
    }
    heading_words = {
        id(w) for w in usable
        if (w["text"] or "").strip().rstrip(":").lower() in _RELATIONSHIP_BY_HEADING
    }
    # Marker glyphs read as words too ("I", "II"). They're amplifiers,
    # not part of any designation -- they produced "I I I SNIPERS".
    labelable = [w for w in _designation_like(usable) if id(w) not in heading_words]

    assignment = _assign_labels(boxes, labelable)

    elements: List[ChartElement] = []
    for box in boxes:
        label = _join_label(assignment.get(id(box), []))
        if not label:
            continue
        marker = _marker_for_box(box, markers)
        heading = None
        for c in containers:
            if _contains(c, box):
                heading = headings_by_container.get(id(c))
                break
        command, label = _split_command_relationship(label)
        elements.append(
            ChartElement(
                designation=label,
                echelon=marker.echelon if marker else None,
                x=float(box["x0"]),
                y=float(box["top"]),
                relationship=_RELATIONSHIP_BY_HEADING.get((heading or "").lower()),
                group_heading=heading,
                command_relationship=command,
            )
        )

    return ChartReading(
        elements=elements,
        proposals=propose_hierarchy(elements),
        unresolved_markers=[m for m in markers if m.unresolved],
    )
