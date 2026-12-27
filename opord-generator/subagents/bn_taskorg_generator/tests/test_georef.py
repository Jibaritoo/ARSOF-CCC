"""Test targets for grid-to-page georeferencing.

Numbers come from the real order's map pages: the city-scale map fits at
roughly 84 pt per 1000m, the wide-area map at roughly 23 pt.
"""

from opord.graphics.georef import fit_page_grid, parse_grid

H, W = 540.0, 720.0


def _word(text, x0, top):
    return {"text": text, "x0": x0, "x1": x0 + 10, "top": top}


def _city_page_words():
    """Northings down the left edge, eastings along the bottom, at the
    spacings measured on page 26 of the real order."""
    words = []
    for label, y in ((82, 26.7), (81, 109.8), (80, 196.3), (79, 279.5), (78, 365.1)):
        words.append(_word(str(label), 3.0, y))
    for label, x in ((90, 31.3), (91, 114.5), (92, 198.9), (93, 283.3), (94, 366.2)):
        words.append(_word(str(label), x, H - 9.0))
    return words


# --- fitting -----------------------------------------------------------------


def test_a_map_page_fits_a_grid():
    grid = fit_page_grid(_city_page_words(), W, H)

    assert grid is not None
    assert abs(abs(grid.easting.scale) - 84) < 3


def test_grid_squares_come_out_square():
    """Northing and easting are fitted independently; their agreeing is
    the main evidence the fit is real rather than coincidence."""
    grid = fit_page_grid(_city_page_words(), W, H)

    assert grid.squares_are_square


def test_the_fit_is_tighter_than_the_grids_the_order_states():
    """A 4-digit grid names a 1000m square, so a fit inside ~100m is
    well within the precision of its own input."""
    grid = fit_page_grid(_city_page_words(), W, H)

    assert grid.worst_case_metres < 100


def test_a_page_with_no_grid_labels_does_not_fit():
    """Guessing a scale would put every symbol in the wrong place."""
    words = [_word("Fayetteville", 200, 200), _word("PL", 300, 300)]

    assert fit_page_grid(words, W, H) is None


def test_classification_banner_fragments_do_not_corrupt_the_fit():
    """Two-digit fragments from the footer sit in the same band as the
    easting labels. They are off the grid's line, so outlier rejection
    removes them and the fit is unchanged."""
    clean = fit_page_grid(_city_page_words(), W, H)
    polluted = fit_page_grid(
        _city_page_words() + [_word("76", 600.0, H - 9.0), _word("98", 650.0, H - 9.0)], W, H)

    assert polluted is not None
    assert abs(polluted.easting.scale - clean.easting.scale) < 1.0
    assert polluted.worst_case_metres < 100


def test_a_hundred_kilometre_rollover_is_unwrapped():
    """Labels run ...98, 99, 00, 01. Sorting them numerically puts the
    00 run first and produced a 75km residual before unwrapping."""
    words = []
    for label, y in ((82, 26.7), (81, 109.8), (80, 196.3)):
        words.append(_word(str(label), 3.0, y))
    for i, label in enumerate((97, 98, 99, 0, 1, 2)):
        words.append(_word(f"{label:02d}", 30.0 + i * 24.0, H - 9.0))

    grid = fit_page_grid(words, W, H)

    assert grid is not None
    assert grid.easting.max_residual < 5, "a rollover must not blow up the residual"


# --- round trip --------------------------------------------------------------


def test_grid_and_page_round_trip():
    grid = fit_page_grid(_city_page_words(), W, H)

    x, y = grid.grid_to_page(93.69, 80.74)
    east, north = grid.page_to_grid(x, y)
    assert abs(east - 93.69) < 0.01
    assert abs(north - 80.74) < 0.01


# --- parsing -----------------------------------------------------------------


def test_a_four_digit_grid_parses_to_fractional_squares():
    assert parse_grid("17S PU 9369 8074") == (93.69, 80.74)


def test_a_three_digit_grid_parses():
    assert parse_grid("17S PU 878 894") == (87.8, 89.4)


def test_a_grid_without_a_zone_prefix_parses():
    assert parse_grid("PU 9369 8074") == (93.69, 80.74)


def test_mismatched_digit_counts_are_refused():
    """'9369 807' is not a valid grid; guessing which half to pad would
    put a symbol a kilometre out."""
    assert parse_grid("17S PU 9369 807") is None


def test_text_with_no_grid_returns_none():
    assert parse_grid("OBJ BEARS is in the municipal district") is None
