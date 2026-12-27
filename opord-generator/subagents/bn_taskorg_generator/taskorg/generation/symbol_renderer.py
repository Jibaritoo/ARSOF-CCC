"""Slice 1O -- draw a unit symbol by composing FM 1-02.2 components.

Follows the Table 1-5 construction process literally: frame, then main
function symbol, then modifiers, then amplifier fields. Nothing here
invents a shape.

WHAT IS DRAWN VS WHAT IS PLACED:
- The frame is drawn. Table 1-1 defines a friendly land unit as a
  rectangle, which is a shape the manual specifies in words.
- The main function symbol is PLACED, never drawn -- either the artwork
  cropped from Table 2-7, or its in-frame lettering (civil affairs is
  "CA", military police "MP").
- The echelon amplifier is placed for the dot-based echelons (artwork
  from Table 2-3) and drawn as text for the bar echelons, whose glyphs
  the manual states in text (I, II, III, X ...).
- Designation is text, per amplifier Fields H and M.

The one proportion used is cited: FM 1-02.2 para 2-4 states "the height
of the echelon amplifier is one-fourth of the size of the height of the
frame." Frame aspect follows the manual's own icon crops (~3:2).
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from PIL import Image, ImageDraw, ImageFont

from ..doctrine.symbols import SymbolSpec, main_function_by_name

ASSET_DIR = Path(__file__).resolve().parent.parent / "doctrine" / "symbol_assets"

# FM 1-02.2 para 2-4: echelon amplifier height is one-fourth of frame height.
_AMPLIFIER_HEIGHT_RATIO = 0.25
# Frame aspect taken from the manual's own Table 2-7 crops (~69x45 pt).
_FRAME_ASPECT = 1.5

_MARGIN = 0.08
_LINE = 3


class UnrenderableSymbolError(ValueError):
    """Raised when a component needed to draw the symbol has no source."""


def _load_font(size: int):
    for name in ("arialbd.ttf", "arial.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _paste_fitted(canvas: Image.Image, asset: Path, box) -> None:
    """Place artwork inside box, preserving aspect. The artwork is used
    as published -- scaled, never redrawn."""
    left, top, right, bottom = box
    bw, bh = max(1, right - left), max(1, bottom - top)
    art = Image.open(asset).convert("RGBA")
    scale = min(bw / art.width, bh / art.height)
    w, h = max(1, int(art.width * scale)), max(1, int(art.height * scale))
    art = art.resize((w, h), Image.LANCZOS)
    canvas.paste(art, (left + (bw - w) // 2, top + (bh - h) // 2), art)


def render_unit_symbol(
    spec: SymbolSpec,
    out_path: str,
    frame_width: int = 320,
    asset_dir: Optional[Path] = None,
) -> str:
    """Compose and write a unit symbol PNG. Returns the path written."""
    assets = Path(asset_dir) if asset_dir else ASSET_DIR

    mf = main_function_by_name(spec.main_function)
    if mf is None:
        raise UnrenderableSymbolError(
            f"'{spec.main_function}' is not in the FM 1-02.2 Table 2-7 inventory. "
            "Add it from the manual rather than improvising a symbol."
        )
    if not spec.echelon.is_renderable:
        raise UnrenderableSymbolError(
            f"The '{spec.echelon.name}' echelon amplifier has neither a text glyph nor artwork "
            f"sourced from FM 1-02.2 Table 2-3, so it cannot be drawn without inventing one."
        )

    frame_h = int(frame_width / _FRAME_ASPECT)
    amp_h = int(frame_h * _AMPLIFIER_HEIGHT_RATIO)
    pad = int(frame_width * _MARGIN)
    label_h = int(frame_h * 0.30)

    W = frame_width + pad * 2
    H = amp_h + frame_h + label_h + pad * 2
    canvas = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    draw = ImageDraw.Draw(canvas)

    fx0, fy0 = pad, pad + amp_h
    fx1, fy1 = fx0 + frame_width, fy0 + frame_h

    # Step 1 -- frame (Table 1-1: friendly land unit is a rectangle).
    draw.rectangle([fx0, fy0, fx1, fy1], outline=(0, 0, 0, 255), width=_LINE)

    # Steps 2-4 -- main function symbol, placed not drawn.
    inner = (fx0 + _LINE * 2, fy0 + _LINE * 2, fx1 - _LINE * 2, fy1 - _LINE * 2)
    if mf.letters:
        font = _load_font(int(frame_h * 0.45))
        tb = draw.textbbox((0, 0), mf.letters, font=font)
        draw.text(
            ((fx0 + fx1 - (tb[2] - tb[0])) // 2, (fy0 + fy1 - (tb[3] - tb[1])) // 2 - tb[1]),
            mf.letters, font=font, fill=(0, 0, 0, 255),
        )
    else:
        art = assets / mf.asset
        if not art.exists():
            raise UnrenderableSymbolError(f"Artwork missing for '{mf.name}': {art}")
        _paste_fitted(canvas, art, inner)

    # Step 5 -- amplifier fields. Field B echelon sits centred above the frame.
    amp_box = (fx0, pad, fx1, pad + amp_h)
    if spec.echelon.glyph:
        font = _load_font(amp_h)
        tb = draw.textbbox((0, 0), spec.echelon.glyph, font=font)
        draw.text(
            ((fx0 + fx1 - (tb[2] - tb[0])) // 2, pad - tb[1] + (amp_h - (tb[3] - tb[1])) // 2),
            spec.echelon.glyph, font=font, fill=(0, 0, 0, 255),
        )
    else:
        _paste_fitted(canvas, assets / spec.echelon.asset, amp_box)

    # Fields H / M -- unit designation, beneath the frame.
    if spec.designation:
        font = _load_font(int(label_h * 0.55))
        tb = draw.textbbox((0, 0), spec.designation, font=font)
        draw.text(
            ((W - (tb[2] - tb[0])) // 2, fy1 + int(label_h * 0.18) - tb[1]),
            spec.designation, font=font, fill=(0, 0, 0, 255),
        )

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(out)
    return str(out)
