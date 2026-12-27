"""Tests for the placeholder extractor -- company attribution (Slice 1K),
command relationship typing (Slice 1B), and direct/general support
separation (Slice 1D). Nothing tested extraction directly before this."""

import pytest

from taskorg.ingestion.extractor import extract_bn_order
from taskorg.models import UnitRelationship

SAMPLE = """\
1. TASK ORGANIZATION

Organic: A/1-23 IN, B/1-23 IN, HHC/1-23 IN

Attached:
- 1st Platoon, D/1-23 AR: OPCON to A/1-23 IN, NLT 220600ZAUG26
- Engineer Squad, 12th EN: TACON to B/1-23 IN, NLT 220600ZAUG26

Detached:
- 3rd Platoon, B/1-23 IN: DET from B/1-23 IN, OPCON to TF Thunder

Direct Support:
- Battery A, 1-14 FA: DS to A/1-23 IN, for duration of operation

General Support:
- Scout Platoon, HHC/1-23 IN: HAB to A/1-23 IN, standing relationship

3. EXECUTION
Control measures: PL AMBER, OBJ RAVEN.
"""


def test_task_org_line_detected():
    order = extract_bn_order(SAMPLE)
    assert order.task_org_line_present is True


def test_organic_units_extracted():
    order = extract_bn_order(SAMPLE)
    names = {u.name for u in order.organic_units}
    assert {"A/1-23 IN", "B/1-23 IN", "HHC/1-23 IN"} <= names


def test_attached_units_have_correct_parent_unit():
    order = extract_bn_order(SAMPLE)
    by_name = {u.name: u.parent_unit for u in order.attached_units}
    assert by_name["1st Platoon, D/1-23 AR"] == "A/1-23 IN"
    assert by_name["Engineer Squad, 12th EN"] == "B/1-23 IN"


def test_attached_units_have_correct_command_relationship():
    order = extract_bn_order(SAMPLE)
    by_name = {u.name: u.command_relationship for u in order.attached_units}
    assert by_name["1st Platoon, D/1-23 AR"] == "OPCON"
    assert by_name["Engineer Squad, 12th EN"] == "TACON"


def test_detached_unit_has_correct_parent_unit():
    order = extract_bn_order(SAMPLE)
    by_name = {u.name: u.parent_unit for u in order.detached_units}
    assert by_name["3rd Platoon, B/1-23 IN"] == "B/1-23 IN"


def test_direct_support_asset_has_correct_parent_unit():
    order = extract_bn_order(SAMPLE)
    by_name = {u.name: u.parent_unit for u in order.direct_support_assets}
    assert by_name["Battery A, 1-14 FA"] == "A/1-23 IN"


def test_general_support_asset_has_correct_parent_unit():
    order = extract_bn_order(SAMPLE)
    by_name = {u.name: u.parent_unit for u in order.general_support_assets}
    assert by_name["Scout Platoon, HHC/1-23 IN"] == "A/1-23 IN"


def test_direct_and_general_support_are_not_mixed():
    order = extract_bn_order(SAMPLE)
    direct_names = {u.name for u in order.direct_support_assets}
    general_names = {u.name for u in order.general_support_assets}
    assert "Scout Platoon, HHC/1-23 IN" not in direct_names
    assert "Battery A, 1-14 FA" not in general_names


def test_hab_verb_sets_is_habitual_tag():
    """The HAB/HABITUAL verb marks a General Support pairing as
    habitual -- a descriptive tag, not a separate relationship."""
    order = extract_bn_order(SAMPLE)
    by_name = {u.name: u.is_habitual for u in order.general_support_assets}
    assert by_name["Scout Platoon, HHC/1-23 IN"] is True


def test_gs_verb_without_habitual_note_leaves_tag_false():
    """A plain GS verb (no HAB) is General Support but NOT tagged
    habitual -- the two are independent."""
    text_with_gs = SAMPLE.replace(
        "- Scout Platoon, HHC/1-23 IN: HAB to A/1-23 IN, standing relationship",
        "- Sniper Section, HHC/1-23 IN: GS to A/1-23 IN, for duration of operation",
    )
    order = extract_bn_order(text_with_gs)
    by_name = {u.name: u.is_habitual for u in order.general_support_assets}
    assert by_name["Sniper Section, HHC/1-23 IN"] is False


def test_capability_note_is_captured():
    """Slice 1H: a trailing '(MICLIC)' note must be captured."""
    text_with_capability = SAMPLE.replace(
        "- Engineer Squad, 12th EN: TACON to B/1-23 IN, NLT 220600ZAUG26",
        "- Engineer Squad, 12th EN: TACON to B/1-23 IN, NLT 220600ZAUG26 (MICLIC)",
    )
    order = extract_bn_order(text_with_capability)
    by_name = {u.name: u.capabilities for u in order.attached_units}
    assert by_name["Engineer Squad, 12th EN"] == ["MICLIC"]


def test_no_capability_note_means_empty_list_not_guessed():
    """Slice 1H: absence of a capability note must not be filled in."""
    order = extract_bn_order(SAMPLE)
    by_name = {u.name: u.capabilities for u in order.attached_units}
    assert by_name["1st Platoon, D/1-23 AR"] == []


def test_multiple_capabilities_are_split_on_comma():
    text_with_capabilities = SAMPLE.replace(
        "- Engineer Squad, 12th EN: TACON to B/1-23 IN, NLT 220600ZAUG26",
        "- Engineer Squad, 12th EN: TACON to B/1-23 IN, NLT 220600ZAUG26 (MICLIC, ACE)",
    )
    order = extract_bn_order(text_with_capabilities)
    by_name = {u.name: u.capabilities for u in order.attached_units}
    assert by_name["Engineer Squad, 12th EN"] == ["MICLIC", "ACE"]


def test_control_measures_detected():
    order = extract_bn_order(SAMPLE)
    names = {m.name for m in order.control_measures}
    assert "Objective" in names


@pytest.mark.parametrize("verb", ["HAB", "HABITUAL"])
def test_habitual_tag_is_captured_under_direct_support_too(verb):
    """Slice 1D: the tag is independent of the support relationship, so a
    habitual pairing listed under Direct Support keeps it -- and stays
    Direct Support."""
    order = extract_bn_order(
        "Task Organization\n\nDirect Support:\n"
        f"- 1st Platoon, A/9 EN: {verb} to A/1-23 IN\n"
        "- FSO Team: DS to A/1-23 IN\n"
    )
    by_name = {u.name: u for u in order.direct_support_assets}
    assert by_name["1st Platoon, A/9 EN"].is_habitual is True
    assert by_name["1st Platoon, A/9 EN"].relationship == UnitRelationship.DIRECT_SUPPORT
    assert by_name["FSO Team"].is_habitual is False
    assert order.general_support_assets == []
