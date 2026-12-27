"""Slice 1F test targets: following a cross-reference into its annex."""

from opord.agents.annex_resolver import index_annexes, references_in, resolve

PAGES = {
    17: "4. (U) Sustainment.\n(U)Refer to Annex F (Sustainment).\n",
    24: ("TAB C (Civil Considerations) to Appendix 1 (Intelligence Estimate) to Annex B\n"
         "UNCLASSIFIED / FOR TRAINING ONLY\n"
         "Civil Considerations (ASCOPE)\n"
         "Areas: The historic district and the municipal district.\n"),
    47: ("Appendix 1 (logistic) to Annex F (Sustainment) to OPORD Tomahawk Strike\n"
         "UNCLASSIFIED / FOR TRAINING ONLY\n"
         "Class I resupply at ATK JETS. CCP established at the Police Station.\n"
         "47\n"),
}


# --- indexing ----------------------------------------------------------------


def test_a_page_is_indexed_under_every_level_of_its_chain():
    """A page headed 'Tab C ... to Appendix 1 ... to Annex B' answers to
    any of the three."""
    index = index_annexes(PAGES)

    assert 24 in index["TAB C"]
    assert 24 in index["APPENDIX 1"]
    assert 24 in index["ANNEX B"]


def test_the_sustainment_annex_is_found():
    assert 47 in index_annexes(PAGES)["ANNEX F"]


# --- reading the pointer -----------------------------------------------------


def test_a_reference_is_read_out_of_a_paragraph():
    assert "ANNEX F" in references_in("(U)Refer to Annex F (Sustainment).")


def test_a_chained_reference_lists_the_most_specific_level_first():
    """The specific level holds the content; broader ones are fallbacks."""
    refs = references_in("Refer to Tab C (Civilian Consideration) to Appendix 1 to Annex B")

    assert refs[0] == "TAB C"
    assert "ANNEX B" in refs


def test_text_with_no_pointer_yields_nothing():
    assert references_in("The AO includes downtown Fayetteville.") == []


# --- following it ------------------------------------------------------------


def test_following_a_reference_returns_the_annex_content_and_its_pages():
    got = resolve("(U)Refer to Annex F (Sustainment).", PAGES)

    body, source_pages, ref = got
    assert "Class I resupply" in body
    assert source_pages == [47]
    assert ref == "ANNEX F"


def test_the_header_and_banner_are_not_returned_as_content():
    body, _, _ = resolve("Refer to Annex F.", PAGES)

    assert "UNCLASSIFIED" not in body
    assert "OPORD Tomahawk Strike" not in body


def test_a_paragraph_does_not_resolve_to_its_own_page():
    """Otherwise Paragraph 4 would 'resolve' to the page it was read
    from and appear to have content it does not."""
    pages = {17: "4. (U) Sustainment. Refer to Annex F.\nAnnex F (Sustainment)\n"}

    assert resolve("Refer to Annex F.", pages, exclude_pages=[17]) is None


def test_an_unresolvable_reference_returns_nothing_rather_than_guessing():
    assert resolve("Refer to Annex Z (Distribution).", PAGES) is None


def test_a_chained_reference_resolves_to_the_specific_level():
    body, source_pages, ref = resolve(
        "Refer to Tab C (Civilian Consideration) to Appendix 1 to Annex B", PAGES)

    assert ref == "TAB C"
    assert "historic district" in body
    assert source_pages == [24]
