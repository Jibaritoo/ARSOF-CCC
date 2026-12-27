"""Slice 1N test targets: corroborating chart elements against order prose.

The false positives asserted against here are real ones from the
Tomahawk Strike order: 'CAS'/'CCA' for a 'CA' search, and the date-time
group '251000RJUN202X' for a '251' search.
"""

from taskorg.ingestion.cross_reference import cross_reference

from taskorg.ingestion.org_chart import ChartElement


def _el(designation):
    return ChartElement(designation=designation, echelon=None, x=0.0, y=0.0)


CHART_PAGE = 19


def test_element_only_on_the_chart_reports_absent():
    """CA 251 appears exactly once in the real order -- on the chart.
    Excluding the chart page is what makes that legible."""
    pages = {CHART_PAGE: "CA 251 Attached", 40: "NCSF FPOL with A/4-23"}

    result = cross_reference([_el("CA 251")], pages, chart_page=CHART_PAGE)

    assert result[0].status == "absent"


def test_ca_does_not_match_cas_or_cca():
    """Both appear in the real order and would swamp a substring match."""
    pages = {40: "PO CCA A co, and B co PO CAS : B co"}

    result = cross_reference([_el("CA 251")], pages, chart_page=CHART_PAGE)

    assert result[0].status == "absent"


def test_251_does_not_match_a_date_time_group():
    pages = {16: "251000RJUN202X 1-23 IN FPOL onto OBJ WHITE DIAMOND"}

    result = cross_reference([_el("CA 251")], pages, chart_page=CHART_PAGE)

    assert result[0].status == "absent"


def test_explicit_relationship_verb_is_recorded_with_its_unit():
    pages = {6: "- 12 EN Squad 1/A: OPCON to A/4-23, standing relationship"}

    result = cross_reference([_el("12 EN")], pages, chart_page=CHART_PAGE)

    assert result[0].status == "relationship_stated"
    assert any("A/4-23" in r.unit for r in result[0].stated_relationships)
    assert any("OPCON" in r.verb.upper() for r in result[0].stated_relationships)


def test_co_occurrence_is_not_treated_as_a_command_relationship():
    """'FPOL with A/4-23' says an element conducts a forward passage of
    lines with A Company. That is a tactical event, not a statement that
    it is task-organized under A Company."""
    pages = {40: "NCSF team from BN Scouts, FPOL with A/4-23 along LANE DIAMOND"}

    result = cross_reference([_el("NCSF Mounted")], pages, chart_page=CHART_PAGE)

    assert result[0].status == "mentioned_only"
    assert result[0].stated_relationships == []


def test_mention_records_its_page_and_line():
    pages = {40: "NCSF team from BN Scouts, FPOL with A/4-23"}

    result = cross_reference([_el("NCSF Mounted")], pages, chart_page=CHART_PAGE)

    m = result[0].mentions[0]
    assert m.page == 40
    assert "FPOL" in m.line


def test_generic_designations_report_not_searchable():
    """Searching for 'HQ' or 'MED' across 54 pages produces noise, not
    evidence. Say so rather than returning it."""
    pages = {40: "HQ element and MED team moved to the CTCP"}

    result = cross_reference([_el("HQ"), _el("MED")], pages, chart_page=CHART_PAGE)

    assert all(r.status == "not_searchable" for r in result)


def test_multi_word_designation_matches_on_the_full_phrase():
    pages = {40: "PSYOP Team 1A20 supported the operation"}

    result = cross_reference([_el("1A20 PSYOP")], pages, chart_page=CHART_PAGE)

    assert result[0].status in ("mentioned_only", "relationship_stated")
    assert result[0].mentions


def test_absent_elements_are_reported_so_gaps_in_the_order_surface():
    """An element the order never mentions again is a finding about the
    order -- its Civil Affairs annex is marked Omitted -- not a defect
    in the reader."""
    pages = {40: "Nothing relevant here"}

    result = cross_reference([_el("CA 251")], pages, chart_page=CHART_PAGE)

    assert result[0].status == "absent"
    assert result[0].mentions == []


def test_trailing_punctuation_is_stripped_from_search_terms():
    """Chart labels carry punctuation ('PSYOP-'). Leaving it on the term
    makes it miss the plain word in prose."""
    pages = {15: "(U) PSYOP"}

    result = cross_reference([_el("1A20 PSYOP-")], pages, chart_page=CHART_PAGE)

    assert result[0].status == "mentioned_only"
    assert result[0].mentions


def test_alphabetic_prefix_of_a_slashed_designation_is_searched():
    """'HHC/4-23' is written in prose as plain 'HHC'."""
    pages = {2: "HHC and FSC: BPT to provide and maintain combat power"}

    result = cross_reference([_el("HHC/4-23")], pages, chart_page=CHART_PAGE)

    assert result[0].status == "mentioned_only"


def test_single_letter_prefix_is_not_searched():
    """'A' from 'A/4-23' is far too generic to search an order for."""
    result = cross_reference([_el("A/4-23")], {2: "A lot of text here"}, chart_page=CHART_PAGE)

    assert "A" not in result[0].search_terms
