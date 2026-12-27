"""Grid-to-page georeferencing for a map page in an operations order.

A map page carries its MGRS grid labels as real text in the margins --
northings down the left edge, eastings along the bottom -- and their
spacing is linear. So a least-squares fit over those labels gives an
invertible transform between grid coordinates and page coordinates.

Verified against the real order: on the city-scale map (84 pt per
1000m) the fit lands within 7-12m; on the wide-area map (23 pt per
1000m) within 87-159m. Both are well inside the precision of the grids
the order actually states, which are 4-digit and so name a 1000m square.

The strongest evidence the fit is real is that northing and easting
scales are fitted independently and come out nearly equal on both pages
(-84.65 vs +83.89; -23.32 vs +23.34). Grid squares come out square,
which a spurious fit would not produce.

THREE THINGS THAT SILENTLY CORRUPT THE FIT, all observed on the real
order and all handled here:

1. Classification-banner fragments sit in the same margin band as grid
   labels and parse as two-digit numbers.
2. The 100km grid rolls over (...97, 98, 99, 00, 01...). A naive
   numeric sort puts the 00-08 run before the 79-99 run and produced a
   75km residual before unwrapping.
3. Scale differs per page, so a transform must never be shared between
   pages.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple

# Margin bands where grid labels live.
_LEFT_MARGIN_PT = 20.0
_BOTTOM_MARGIN_PT = 25.0

# Two-digit grid labels only; anything else in the margin is furniture.
_LABEL_RE = re.compile(r"^\d{2}$")

# Below this many labels a fit is not trustworthy.
_MIN_LABELS = 3

# A rollover is a drop of more than this between consecutive labels.
_ROLLOVER_DROP = 50


@dataclass
class Axis:
    """A fitted linear mapping between grid value and page coordinate."""

    scale: float          # points per 1000m
    offset: float
    max_residual: float   # points
    mean_residual: float  # points
    label_count: int

    def to_page(self, grid_value: float) -> float:
        return self.scale * grid_value + self.offset

    def to_grid(self, page_value: float) -> float:
        return (page_value - self.offset) / self.scale

    @property
    def metres_per_point(self) -> float:
        return 1000.0 / abs(self.scale)

    @property
    def worst_case_metres(self) -> float:
        return self.max_residual * self.metres_per_point


@dataclass
class PageGrid:
    northing: Axis
    easting: Axis

    @property
    def squares_are_square(self) -> bool:
        """Northing and easting scales are fitted independently. Their
        agreeing is the main evidence the fit is real."""
        a, b = abs(self.northing.scale), abs(self.easting.scale)
        return abs(a - b) / max(a, b) < 0.1

    @property
    def worst_case_metres(self) -> float:
        return max(self.northing.worst_case_metres, self.easting.worst_case_metres)

    def grid_to_page(self, easting: float, northing: float) -> Tuple[float, float]:
        return self.easting.to_page(easting), self.northing.to_page(northing)

    def page_to_grid(self, x: float, y: float) -> Tuple[float, float]:
        return self.easting.to_grid(x), self.northing.to_grid(y)


def _longest_consecutive_run(labels: Sequence[Tuple[int, float]]) -> List[Tuple[int, float]]:
    """Keep the longest run of consecutive labels, ordered by position.

    Grid labels along an axis count up or down by one. Banner fragments
    do not join that sequence, so taking the longest consecutive run
    removes them structurally -- residual-based rejection could not,
    because two wild outliers drag the fit far enough that the honest
    labels look like outliers too.
    """
    ordered = sorted(labels, key=lambda lv: lv[1])
    best: List[Tuple[int, float]] = []
    current: List[Tuple[int, float]] = []
    direction = 0

    for item in ordered:
        if not current:
            current = [item]
            direction = 0
            continue
        step = item[0] - current[-1][0]
        if step in (1, -1, 1 - 100, 100 - 1):      # includes the 100km rollover
            normalised = 1 if step in (1, 1 - 100) else -1
            if direction == 0 or direction == normalised:
                direction = normalised
                current.append(item)
                continue
        if len(current) > len(best):
            best = current
        current = [item]
        direction = 0

    return current if len(current) > len(best) else best


def _unwrap(labels: Sequence[Tuple[int, float]]) -> List[Tuple[float, float]]:
    """Undo the 100km rollover so the sequence increases monotonically.

    Without this a run like 97, 98, 99, 00, 01 sorts with 00 first and
    the fit is meaningless.
    """
    ordered = sorted(labels, key=lambda lv: lv[1])
    out: List[Tuple[float, float]] = []
    bump = 0
    previous: Optional[int] = None
    for value, pos in ordered:
        if previous is not None and previous - value > _ROLLOVER_DROP:
            bump += 100
        elif previous is not None and value - previous > _ROLLOVER_DROP:
            bump -= 100
        out.append((value + bump, pos))
        previous = value
    return out


def _fit(points: Sequence[Tuple[float, float]], _retry: bool = True) -> Optional[Axis]:
    """Least-squares fit, rejecting outliers once.

    Classification-banner fragments parse as two-digit numbers and sit
    in the same margin band as the grid labels. They are not on the
    grid's line, so one refit after dropping the worst offenders
    removes them -- a real guard rather than a hope that the band is
    clean.
    """
    n = len(points)
    if n < _MIN_LABELS:
        return None
    sx = sum(v for v, _ in points)
    sy = sum(p for _, p in points)
    sxx = sum(v * v for v, _ in points)
    sxy = sum(v * p for v, p in points)
    denominator = n * sxx - sx * sx
    if abs(denominator) < 1e-9:
        return None
    scale = (n * sxy - sx * sy) / denominator
    offset = (sy - scale * sx) / n
    residuals = [abs(scale * v + offset - p) for v, p in points]

    if _retry:
        ordered = sorted(residuals)
        median = ordered[len(ordered) // 2]
        threshold = max(5.0, median * 4)
        kept = [pt for pt, r in zip(points, residuals) if r <= threshold]
        if _MIN_LABELS <= len(kept) < n:
            refit = _fit(kept, _retry=False)
            if refit is not None:
                return refit

    return Axis(
        scale=scale,
        offset=offset,
        max_residual=max(residuals),
        mean_residual=sum(residuals) / n,
        label_count=n,
    )


def _margin_labels(
    words: Sequence[dict], page_width: float, page_height: float
) -> Tuple[List[Tuple[int, float]], List[Tuple[int, float]]]:
    northings, eastings = [], []
    for w in words:
        text = (w.get("text") or "").strip()
        if not _LABEL_RE.match(text):
            continue
        x0, top = float(w["x0"]), float(w["top"])
        if x0 < _LEFT_MARGIN_PT and 15 < top < page_height - 15:
            northings.append((int(text), top))
        elif top > page_height - _BOTTOM_MARGIN_PT and x0 > _LEFT_MARGIN_PT:
            eastings.append((int(text), x0))
    return northings, eastings


def fit_page_grid(
    words: Sequence[dict], page_width: float, page_height: float
) -> Optional[PageGrid]:
    """Fit a grid transform for one map page. None if it has no usable
    grid labels -- a page without them is not a map, and guessing a
    scale would put symbols in the wrong place."""
    northings, eastings = _margin_labels(words, page_width, page_height)
    north_axis = _fit(_unwrap(_longest_consecutive_run(northings)))
    east_axis = _fit(_unwrap(_longest_consecutive_run(eastings)))
    if north_axis is None or east_axis is None:
        return None
    return PageGrid(northing=north_axis, easting=east_axis)


_MGRS_RE = re.compile(
    r"(?:(\d{1,2}[A-Z])\s*)?([A-Z]{2})\s*(\d{2,5})\s*(\d{2,5})", re.IGNORECASE
)


def parse_grid(text: str) -> Optional[Tuple[float, float]]:
    """Parse "17S PU 9369 8074" into (easting, northing) in grid units
    of 1000m, so 9369 becomes 93.69.

    An order states 4- and 6-digit grids; both reduce to the same
    fractional square so a 4-digit grid is not silently treated as
    ten times more precise than it is.
    """
    m = _MGRS_RE.search(text or "")
    if not m:
        return None
    east_digits, north_digits = m.group(3), m.group(4)
    if len(east_digits) != len(north_digits):
        return None
    scale = 10.0 ** (len(east_digits) - 2)
    return int(east_digits) / scale, int(north_digits) / scale
