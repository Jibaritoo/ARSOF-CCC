"""Slice 1M test targets: reconstructing an org chart from text coordinates.

Tests run against synthetic glyph dicts shaped like pdfplumber's `chars`,
so they're hermetic and don't need the real 4.4MB OPORD. The shapes are
taken from measurements of the real Annex A Exhibit 1 (page 19).
"""

from taskorg.ingestion.org_chart import (
    ChartElement,
    detect_echelon_markers,
    extract_chart_elements,
    propose_hierarchy,
    render_draft_transcription,
)


def _char(text, x0, top, size=14.0, width=4.13):
    return {"text": text, "x0": x0, "x1": x0 + width, "top": top, "size": size, "width": width}


def _word(text, x0, top):
    return {"text": text, "x0": x0, "x1": x0 + 6 * len(text), "top": top}


# --- marker detection -------------------------------------------------------


def test_single_i_glyph_is_a_company_marker():
    markers = detect_echelon_markers([_char("I", 68.0, 71.5)])

    assert len(markers) == 1
    assert markers[0].echelon == "company"


def test_two_adjacent_i_glyphs_are_a_battalion_marker():
    """Measured on page 19: 'II' above 4-23 IN (S), x0 355.9 and 360.0."""
    markers = detect_echelon_markers([_char("I", 355.9, 25.9), _char("I", 360.0, 25.9)])

    assert len(markers) == 1
    assert markers[0].echelon == "battalion"


def test_three_adjacent_i_glyphs_are_a_regiment_marker():
    chars = [_char("I", 100.0, 50.0), _char("I", 104.1, 50.0), _char("I", 108.2, 50.0)]
    markers = detect_echelon_markers(chars)

    assert len(markers) == 1
    # FM 1-02.2 Table 2-3 names this echelon "regiment or group", not
    # "regiment" -- the earlier name here was invented, and the cited
    # table corrected it.
    assert markers[0].echelon == "regiment or group"


def test_separate_columns_do_not_merge_into_one_marker():
    """Five company markers across the page must stay five, not become
    one five-wide run."""
    chars = [_char("I", x, 72.0) for x in (68.0, 187.6, 308.6, 428.3, 548.5)]
    markers = detect_echelon_markers(chars)

    assert len(markers) == 5
    assert all(m.echelon == "company" for m in markers)


def test_mixed_size_cluster_is_flagged_not_guessed():
    """The cluster above SNIPERS on page 19 mixes glyph sizes (3.5 wide-
    and-short, 12.0 normal). It must not be forced into an echelon."""
    chars = [
        _char("I", 55.8, 227.3, size=3.5, width=12.0),
        _char("I", 67.9, 227.5, size=3.5, width=12.0),
        _char("I", 66.4, 228.7, size=12.0, width=3.53),
    ]
    markers = detect_echelon_markers(chars)

    assert any(m.echelon is None and m.unresolved for m in markers), (
        "A marker cluster that doesn't classify cleanly must surface as unresolved"
    )


def test_letter_i_inside_a_designation_is_not_a_marker():
    """'4-23 IN (S)' contains an I. Markers are standalone runs, not any
    I character. Sized at 14.0 deliberately, so this can only pass by
    detecting the adjacent 'N' -- not by a size threshold."""
    chars = [
        _char("4", 386.8, 57.6),
        _char("-", 391.6, 57.6),
        _char("2", 394.7, 57.6),
        _char("3", 399.5, 57.6),
        _char(" ", 404.3, 57.6),
        _char("I", 406.0, 57.6, width=2.65),
        _char("N", 408.6, 57.6),
    ]
    markers = detect_echelon_markers(chars)

    assert markers == [] or all(m.unresolved for m in markers)


def test_letter_i_inside_a_title_word_is_not_a_marker():
    """Regression from real page 19: the I in 'STRIKE' in the exhibit
    title was read as a company marker."""
    chars = [
        _char("S", 565.0, 5.9, size=12.0),
        _char("T", 571.0, 5.9, size=12.0),
        _char("R", 577.0, 5.9, size=12.0),
        _char("I", 583.0, 5.9, size=12.0, width=2.6),
        _char("K", 586.0, 5.9, size=12.0),
        _char("E", 592.0, 5.9, size=12.0),
    ]
    assert detect_echelon_markers(chars) == []


def test_mixed_cluster_does_not_leak_a_bare_company_marker():
    """Regression from real page 19: the SNIPERS cluster's size-12.0
    glyph escaped the mixed-size check and was typed 'company' on its
    own -- labelling a sniper squad a company."""
    chars = [
        _char("I", 55.8, 227.3, size=3.5, width=12.0),
        _char("I", 67.9, 227.5, size=3.5, width=12.0),
        _char("I", 66.4, 228.7, size=12.0, width=3.53),
    ]
    markers = detect_echelon_markers(chars)

    assert not any(m.echelon == "company" for m in markers)


# --- element extraction -----------------------------------------------------


def test_designation_is_paired_with_the_marker_above_it():
    chars = [_char("I", 187.6, 72.4)]
    words = [_word("A/4-23", 213.1, 105.8)]

    elements = extract_chart_elements(chars, words)

    a = next(e for e in elements if e.designation == "A/4-23")
    assert a.echelon == "company"


def test_element_with_no_marker_keeps_echelon_unset():
    elements = extract_chart_elements([], [_word("MRTRS", 91.9, 152.9)])

    mrtrs = next(e for e in elements if e.designation == "MRTRS")
    assert mrtrs.echelon is None


def test_marker_far_above_is_not_paired_with_a_distant_designation():
    """A marker at the top of the page must not claim a designation near
    the bottom just because nothing closer exists."""
    chars = [_char("I", 100.0, 20.0)]
    words = [_word("SNIPERS", 100.0, 480.0)]

    elements = extract_chart_elements(chars, words)

    snipers = next(e for e in elements if e.designation == "SNIPERS")
    assert snipers.echelon is None


# --- hierarchy proposals ----------------------------------------------------


def _page19_like():
    return [
        ChartElement(designation="4-23 IN (S)", echelon="battalion", x=386.8, y=57.6),
        ChartElement(designation="HHC/4-23", echelon="company", x=93.5, y=104.9),
        ChartElement(designation="A/4-23", echelon="company", x=213.1, y=105.8),
        ChartElement(designation="MRTRS", echelon=None, x=91.9, y=152.9),
        ChartElement(designation="CA 251", echelon=None, x=62.8, y=468.1),
    ]


def test_every_hierarchy_proposal_is_flagged_for_verification():
    proposals = propose_hierarchy(_page19_like())

    assert proposals
    assert all(p.requires_verification for p in proposals), (
        "Column geometry is evidence, not proof -- nothing here may be asserted as fact"
    )


def test_proposal_carries_the_evidence_it_used():
    proposals = propose_hierarchy(_page19_like())

    mrtrs = next(p for p in proposals if p.child == "MRTRS")
    assert mrtrs.parent == "HHC/4-23"
    assert mrtrs.evidence, "A proposal must say why it was made, so a human can check it"


def test_ca251_column_proposal_is_not_stated_as_fact():
    """Standing regression case. The SME ruled CA 251 is attached to
    A/4-23, but it sits in HHC's column. The reader may propose HHC; it
    must never assert it."""
    proposals = propose_hierarchy(_page19_like())

    ca = next(p for p in proposals if p.child == "CA 251")
    assert ca.requires_verification


# --- draft output -----------------------------------------------------------


def test_draft_transcription_is_labelled_unverified():
    draft = render_draft_transcription(_page19_like(), propose_hierarchy(_page19_like()))

    lowered = draft.lower()
    assert "unverified" in lowered or "proposed" in lowered
    assert "verify" in lowered


def test_draft_states_that_relationship_was_not_determined():
    """A marker gives echelon, never relationship. The real chart shows
    'FWD SPT FSC' with a company marker even though it is General
    Support -- so listing detected companies under 'Organic:' is a
    placeholder that has to be labelled as one."""
    draft = render_draft_transcription(_page19_like(), propose_hierarchy(_page19_like()))

    lowered = draft.lower()
    assert "relationship" in lowered
    assert "placeholder" in lowered or "not determined" in lowered


def test_draft_transcription_round_trips_through_the_extractor():
    """The whole point is that a human corrects the draft and feeds it
    back into the existing pipeline."""
    from taskorg.ingestion.extractor import extract_bn_order

    draft = render_draft_transcription(_page19_like(), propose_hierarchy(_page19_like()))
    order = extract_bn_order(draft)

    names = {u.name for u in order.organic_units}
    assert "A/4-23" in names
    assert "HHC/4-23" in names


def test_marker_glyphs_and_page_furniture_are_not_read_as_units():
    """Regression from real page 19: the marker glyphs themselves, the
    exhibit caption and the classification banner all appeared as
    'attached units' in the draft."""
    chars = [_char("I", 68.0, 71.5)]
    words = [
        _word("HHC/4-23", 93.5, 104.9),
        _word("I", 68.0, 71.5),
        _word("II", 355.9, 25.9),
        _word("Exhibit 1 (Task Organization Chart) to Annex A", 132.5, 5.9),
        _word("UNCLASSIFIED / FOR TRAINING ONLY", 590.3, 526.2),
    ]

    names = {e.designation for e in extract_chart_elements(chars, words)}

    assert "HHC/4-23" in names
    assert "I" not in names and "II" not in names
    assert not any("Exhibit" in n or "UNCLASSIFIED" in n for n in names)


# --- box-driven reading (Slice 1M, box detection) ---------------------------

from taskorg.ingestion.org_chart import read_chart


def _rect(x0, top, w, h):
    return {"x0": x0, "x1": x0 + w, "top": top, "bottom": top + h}


UNIT_BOX = (42.6, 29.4)


def test_unit_box_yields_one_element_with_label_to_its_right():
    """Measured geometry: box x=[166.8,209.4] y=[85.7,115.2], label
    'A/4-23' at x=213.1 y=105.8, marker 'I' at x=187.6 y=72.4."""
    reading = read_chart(
        chars=[_char("I", 187.6, 72.4)],
        words=[_word("A/4-23", 213.1, 105.8)],
        rects=[_rect(166.8, 85.7, *UNIT_BOX)],
        page_width=720,
        page_height=540,
    )

    assert len(reading.elements) == 1
    assert reading.elements[0].designation == "A/4-23"
    assert reading.elements[0].echelon == "company"


def test_multi_line_label_becomes_one_element():
    """Regression: 'NCSF' / 'Mounted' / 'OPCON' are three lines of one
    box and were emitted as three units."""
    reading = read_chart(
        chars=[],
        words=[_word("NCSF", 211.1, 502.5), _word("Mounted", 211.1, 513.6),
               _word("OPCON", 211.1, 524.4)],
        rects=[_rect(166.0, 498.0, *UNIT_BOX)],
        page_width=720,
        page_height=540,
    )

    assert len(reading.elements) == 1
    assert "NCSF" in reading.elements[0].designation
    assert "Mounted" in reading.elements[0].designation
    # OPCON is deliberately lifted out of the designation into
    # command_relationship -- see the command-relationship test below.
    assert reading.elements[0].command_relationship == "OPCON"


def test_heading_inside_a_container_sets_relationship_and_is_not_a_unit():
    """Per the SME: a heading describes the units under it. It carries
    the relationship an echelon marker cannot, and is never a unit."""
    reading = read_chart(
        chars=[],
        words=[_word("Attached", 214.3, 432.7), _word("PSYOP- 6x PAX", 211.1, 449.7)],
        rects=[_rect(161.6, 347.6, 111.1, 191.9), _rect(166.0, 445.0, *UNIT_BOX)],
        page_width=720,
        page_height=540,
    )

    names = {e.designation for e in reading.elements}
    assert "Attached" not in names, "A heading describes units; it is not one"
    psyop = next(e for e in reading.elements if "PSYOP" in e.designation)
    assert psyop.relationship == "attached"


def test_box_outside_any_container_is_not_marked_attached():
    reading = read_chart(
        chars=[_char("I", 187.6, 72.4)],
        words=[_word("A/4-23", 213.1, 105.8)],
        rects=[_rect(166.8, 85.7, *UNIT_BOX)],
        page_width=720,
        page_height=540,
    )

    assert reading.elements[0].relationship != "attached"


def test_page_sized_rect_is_not_treated_as_a_container():
    reading = read_chart(
        chars=[],
        words=[_word("A/4-23", 213.1, 105.8)],
        rects=[_rect(0, 0, 720, 540), _rect(166.8, 85.7, *UNIT_BOX)],
        page_width=720,
        page_height=540,
    )

    assert len(reading.elements) == 1
    assert reading.elements[0].relationship != "attached"


def test_text_belonging_to_no_box_is_not_emitted_as_a_unit():
    """List numbers and captions must not become units."""
    reading = read_chart(
        chars=[],
        words=[_word("1.", 530.6, 326.3), _word("DIRECT SUPPORT ASSETS:", 542.4, 311.9)],
        rects=[],
        page_width=720,
        page_height=540,
    )

    assert reading.elements == []


def test_marker_glyphs_do_not_leak_into_a_label():
    """Regression: the unresolved marker above SNIPERS was read as words
    and produced the designation 'I I I SNIPERS'."""
    reading = read_chart(
        chars=[],
        words=[_word("I", 55.8, 227.3), _word("I", 66.4, 228.7), _word("SNIPERS", 94.9, 245.2)],
        rects=[_rect(47.1, 225.0, *UNIT_BOX)],
        page_width=720,
        page_height=540,
    )

    assert reading.elements[0].designation == "SNIPERS"


def test_label_words_read_left_to_right_within_a_line():
    """Regression: 'CA' sat 2pt lower than '251', so sorting on raw top
    emitted '251 CA'."""
    reading = read_chart(
        chars=[],
        words=[_word("251", 100.5, 466.1), _word("CA", 62.8, 468.1)],
        rects=[_rect(49.0, 456.0, *UNIT_BOX)],
        page_width=720,
        page_height=540,
    )

    assert reading.elements[0].designation == "CA 251"


def test_command_relationship_is_lifted_out_of_the_box_label():
    """The chart label 'NCSF Mounted OPCON' states both identity and
    command relationship. OPCON appears nowhere outside the chart in the
    real order, so burying it in the designation would lose the only
    statement of it the document contains."""
    reading = read_chart(
        chars=[],
        words=[_word("NCSF", 211.1, 502.5), _word("Mounted", 211.1, 513.6),
               _word("OPCON", 211.1, 524.4)],
        rects=[_rect(166.0, 498.0, *UNIT_BOX)],
        page_width=720,
        page_height=540,
    )

    el = reading.elements[0]
    assert el.command_relationship == "OPCON"
    assert "OPCON" not in el.designation
    assert "NCSF" in el.designation


def test_label_without_a_command_verb_keeps_its_designation_intact():
    reading = read_chart(
        chars=[],
        words=[_word("MRTRS", 91.9, 152.9)],
        rects=[_rect(47.2, 133.2, *UNIT_BOX)],
        page_width=720,
        page_height=540,
    )

    assert reading.elements[0].command_relationship is None
    assert reading.elements[0].designation == "MRTRS"


def test_label_in_the_footer_band_survives_when_it_is_not_furniture():
    """Real page 19: one column's OPCON sits at y=525.6 on a 540pt page,
    while the classification banner sits at y=526.2 -- the same line. A
    blanket margin filter drops both, losing a stated command
    relationship, so furniture has to be identified by content."""
    reading = read_chart(
        chars=[],
        words=[_word("NCSF", 211.1, 504.0), _word("Mounted", 211.1, 514.8),
               _word("OPCON", 211.1, 525.6),
               _word("UNCLASSIFIED", 590.3, 526.2), _word("TRAINING", 657.5, 526.2)],
        rects=[_rect(166.0, 498.0, *UNIT_BOX)],
        page_width=720,
        page_height=540,
    )

    assert reading.elements[0].command_relationship == "OPCON"


def test_banner_words_in_the_footer_band_are_still_dropped():
    reading = read_chart(
        chars=[],
        words=[_word("NCSF", 211.1, 504.0),
               _word("UNCLASSIFIED", 215.0, 526.2), _word("TRAINING", 240.0, 526.2)],
        rects=[_rect(166.0, 498.0, *UNIT_BOX)],
        page_width=720,
        page_height=540,
    )

    assert "UNCLASSIFIED" not in reading.elements[0].designation
    assert "TRAINING" not in reading.elements[0].designation
