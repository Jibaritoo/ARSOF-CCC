"""Slice 1O test targets: composing a unit symbol from FM 1-02.2 parts."""

import pytest
from PIL import Image

from taskorg.doctrine.symbols import compose_symbol
from taskorg.generation.symbol_renderer import UnrenderableSymbolError, render_unit_symbol


def test_renders_a_pictorial_unit_symbol(tmp_path):
    spec = compose_symbol(main_function="infantry", echelon="battalion", designation="4-23 IN (S)")
    out = render_unit_symbol(spec, str(tmp_path / "bn.png"))

    img = Image.open(out)
    assert img.width > 0 and img.height > 0


def test_renders_a_lettered_unit_symbol(tmp_path):
    """Civil affairs is drawn as the letters CA inside the frame."""
    spec = compose_symbol(main_function="civil affairs", echelon="team", designation="CA 251")
    out = render_unit_symbol(spec, str(tmp_path / "ca.png"))

    assert Image.open(out).width > 0


def test_amplifier_occupies_a_quarter_of_the_frame_height(tmp_path):
    """FM 1-02.2 para 2-4: the echelon amplifier's height is one-fourth
    of the frame's height. The canvas is sized from that, so a change to
    the ratio changes the output dimensions."""
    spec = compose_symbol(main_function="infantry", echelon="company", designation="A/4-23")
    out = render_unit_symbol(spec, str(tmp_path / "co.png"), frame_width=300)

    img = Image.open(out)
    frame_h = int(300 / 1.5)
    expected_h = int(frame_h * 0.25) + frame_h + int(frame_h * 0.30) + int(300 * 0.08) * 2
    assert img.height == expected_h


def test_echelon_with_no_sourced_amplifier_refuses_to_draw(tmp_path):
    """Crew and detachment have no amplifier glyph and no artwork in
    Table 2-3. Drawing one would mean inventing it."""
    spec = compose_symbol(main_function="infantry", echelon="crew", designation="Crew 1")

    with pytest.raises(UnrenderableSymbolError):
        render_unit_symbol(spec, str(tmp_path / "crew.png"))


def test_unknown_main_function_refuses_rather_than_improvising(tmp_path):
    spec = compose_symbol(main_function="infantry", echelon="company", designation="A/4-23")
    spec.main_function = "space marines"

    with pytest.raises(UnrenderableSymbolError):
        render_unit_symbol(spec, str(tmp_path / "x.png"))


def test_dot_amplifier_echelons_render(tmp_path):
    """Team, squad, section and platoon have artwork rather than a text
    glyph -- they must still draw."""
    for ech in ("team", "squad", "section", "platoon"):
        spec = compose_symbol(main_function="infantry", echelon=ech, designation=ech.upper())
        out = render_unit_symbol(spec, str(tmp_path / f"{ech}.png"))
        assert Image.open(out).width > 0
