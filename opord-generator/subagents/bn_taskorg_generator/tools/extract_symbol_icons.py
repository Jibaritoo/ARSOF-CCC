"""Extract Main function symbol artwork from FM 1-02.2, Table 2-7.

Reproducible on purpose: the source PDF is not committed (it is large and
is the user's own doctrine copy), so this script records exactly how the
committed PNGs in taskorg/doctrine/symbol_assets/ were produced. Re-run
it against the manual to regenerate or extend them.

Why crop the manual's artwork rather than draw the icons: FM 1-02.2
carries the symbols as raster images with no vector geometry, and the
SME's instruction is to take what exists and apply it, not to invent.
Frames and echelon amplifiers ARE drawn by the renderer -- those are
simple shapes the manual defines in words. Branch icons are not.

Usage:
    python tools/extract_symbol_icons.py "<path to FM 1-02.2 pdf>"
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pdfplumber

# Table 2-7 "Main function symbols for units" spans these PDF pages.
TABLE_2_7_PAGES = range(42, 58)

# The Symbol column, measured off the table. The Construct Example
# column sits further right (x ~= 400-520) and is deliberately excluded:
# it shows a fully built example symbol, not the bare main function icon.
SYMBOL_COLUMN = (250.0, 375.0)

DASH = "—"
RESOLUTION = 300

# Curated allowlist: the branches that actually appear in the orders this
# project handles. Each entry pins the page the row is expected on, so a
# mis-pairing fails loudly instead of silently saving the wrong icon.
# `occurrence` disambiguates repeated names (page 48 has two infantry
# rows: plain, then mechanized).
WANTED = [
    ("infantry", 48, 0, "infantry"),
    ("infantry", 48, 1, "infantry_mechanized"),
    ("armor (tracked)", 46, 0, "armor"),
    ("anti-armor (anti-tank)", 46, 0, "anti_armor"),
    ("cavalry (reconnaissance)", 47, 0, "cavalry"),
    ("reconnaissance", 47, 0, "reconnaissance"),
    ("mortar", 48, 0, "mortar"),
    ("field artillery", 45, 0, "field_artillery"),
    ("air defense artillery", 44, 0, "air_defense_artillery"),
    ("short-range air defense", 46, 0, "short_range_air_defense"),
    ("engineer", 49, 0, "engineer"),
    ("signal", 44, 0, "signal"),
    ("interpreter or translator", 43, 0, "interpreter"),
    ("military police", 50, 0, "military_police"),
    ("medical", 54, 0, "medical"),
    ("maintenance", 54, 0, "maintenance"),
    ("sustainment", 55, 0, "sustainment"),
    ("civil affairs", 56, 0, "civil_affairs"),
    ("Psychological Operations", 56, 0, "psychological_operations"),
]


def _rows_with_names(page):
    """Function-name rows: <name> em-dash <definition>, left column."""
    lines = {}
    for w in page.extract_words():
        lines.setdefault(round(float(w["top"]) / 3.0), []).append(w)

    rows = []
    for key in sorted(lines):
        ws = sorted(lines[key], key=lambda w: float(w["x0"]))
        text = " ".join(w["text"] for w in ws)
        if DASH not in text or float(ws[0]["x0"]) > 200:
            continue
        name = text.split(DASH)[0].strip()
        if name and len(name) <= 60:
            rows.append({"name": name, "top": float(ws[0]["top"])})
    return rows


def _symbol_icons(page):
    return sorted(
        (im for im in page.images
         if SYMBOL_COLUMN[0] <= float(im["x0"]) and float(im["x1"]) <= SYMBOL_COLUMN[1]),
        key=lambda im: float(im["top"]),
    )


def _icon_for(page, row):
    """The Symbol-column icon whose top is nearest the row's first line."""
    best, best_d = None, None
    for im in _symbol_icons(page):
        d = abs(float(im["top"]) - row["top"])
        if d < 60 and (best_d is None or d < best_d):
            best, best_d = im, d
    return best


# Table 2-3 "Echelon and non-echelon amplifiers" spans these PDF pages.
TABLE_2_3_PAGES = range(29, 32)

# The Amplifier column on Table 2-3. The Construct Example column sits
# beyond x ~= 400 and is excluded.
AMPLIFIER_COLUMN = (260.0, 380.0)

# Echelons whose amplifier is drawn as dots rather than written as bars.
# The bar echelons (company "I", battalion "II" ... theater "XXXXXX")
# extract from the manual's text and need no artwork -- a renderer draws
# them directly. Only these need cropping.
#
# crew and detachment are deliberately absent. Aligning artwork to row
# names shows the page has no amplifier image on their rows: the slashed
# circle sits on team's line (y 486 vs team 486.2, crew 453.2) and the
# three dots on platoon's (y 154 vs platoon 118.2, detachment 161.6). An
# earlier pass with a loose tolerance let each of them claim a
# neighbour's artwork, which is how the absence was found.
WANTED_AMPLIFIERS = [
    ("team", 29, "amp_team"),
    ("squad", 29, "amp_squad"),
    ("section", 29, "amp_section"),
    ("platoon", 30, "amp_platoon"),
]


def _amplifier_icons(page):
    return sorted(
        (im for im in page.images
         if AMPLIFIER_COLUMN[0] <= float(im["x0"]) and float(im["x1"]) <= AMPLIFIER_COLUMN[1]),
        key=lambda im: float(im["top"]),
    )


def extract_amplifiers(pdf, out_dir: Path):
    """Crop the dot-based echelon amplifiers from Table 2-3."""
    written, failed = 0, []
    by_page = {n: (pdf.pages[n - 1], _rows_with_names(pdf.pages[n - 1])) for n in TABLE_2_3_PAGES}

    for wanted_name, page_no, slug in WANTED_AMPLIFIERS:
        page, rows = by_page.get(page_no, (None, []))
        match = next((r for r in rows if r["name"].strip().lower() == wanted_name), None)
        if match is None:
            failed.append(f"{slug}: '{wanted_name}' row not found on p{page_no}")
            continue

        # Artwork sits on or below its row's first line, never above it.
        # Matching on absolute distance let a row claim the image
        # belonging to the row beneath it.
        best, best_d = None, None
        for im in _amplifier_icons(page):
            d = float(im["top"]) - match["top"]
            if 0 <= d < 45 and (best_d is None or d < best_d):
                best, best_d = im, d
        if best is None:
            failed.append(f"{slug}: no Amplifier-column artwork beside '{wanted_name}' on p{page_no}")
            continue

        bbox = (float(best["x0"]), float(best["top"]), float(best["x1"]), float(best["bottom"]))
        page.crop(bbox).to_image(resolution=RESOLUTION).save(str(out_dir / f"{slug}.png"))
        print(f"  {slug:28} p{page_no:>3}  bbox={tuple(round(v, 1) for v in bbox)}")
        written += 1

    return written, failed


def main(pdf_path: str, out_dir: Path) -> int:
    out_dir.mkdir(parents=True, exist_ok=True)
    pdf = pdfplumber.open(pdf_path)

    by_page = {}
    for n in TABLE_2_7_PAGES:
        page = pdf.pages[n - 1]
        by_page[n] = (page, _rows_with_names(page))

    written, failed = 0, []
    for wanted_name, page_no, occurrence, slug in WANTED:
        page, rows = by_page.get(page_no, (None, []))
        if page is None:
            failed.append(f"{slug}: page {page_no} outside Table 2-7")
            continue

        matches = [r for r in rows if r["name"].strip().lower() == wanted_name.strip().lower()]
        if len(matches) <= occurrence:
            failed.append(f"{slug}: '{wanted_name}' occurrence {occurrence} not found on p{page_no}")
            continue

        icon = _icon_for(page, matches[occurrence])
        if icon is None:
            failed.append(f"{slug}: no Symbol-column icon beside '{wanted_name}' on p{page_no}")
            continue

        bbox = (float(icon["x0"]), float(icon["top"]), float(icon["x1"]), float(icon["bottom"]))
        page.crop(bbox).to_image(resolution=RESOLUTION).save(str(out_dir / f"{slug}.png"))
        print(f"  {slug:28} p{page_no:>3}  bbox={tuple(round(v, 1) for v in bbox)}")
        written += 1

    print(f"\n-- echelon amplifiers (Table 2-3) --")
    amp_written, amp_failed = extract_amplifiers(pdf, out_dir)
    failed.extend(amp_failed)
    written += amp_written

    print(f"\nwrote {written} image(s) to {out_dir}")
    if failed:
        print(f"{len(failed)} FAILED -- not written:")
        for f in failed:
            print(f"  {f}")
    return 0 if not failed else 1


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        raise SystemExit(2)
    here = Path(__file__).resolve().parent.parent
    raise SystemExit(main(sys.argv[1], here / "taskorg" / "doctrine" / "symbol_assets"))
