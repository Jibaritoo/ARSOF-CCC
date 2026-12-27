"""Slice 1B/1C/1D test targets: validate attached/detached/direct
support/general support units are listed; flag missing elements
independently."""

from taskorg.analysis.attached import identify_attached_units
from taskorg.analysis.detached import identify_detached_units
from taskorg.analysis.support_assets import identify_support_assets


def test_complete_order_has_no_attachment_flags(complete_order):
    assert identify_attached_units(complete_order) == []


def test_complete_order_has_no_detachment_flags(complete_order):
    assert identify_detached_units(complete_order) == []


def test_complete_order_has_no_support_asset_flags(complete_order):
    assert identify_support_assets(complete_order) == []


def test_empty_order_flags_missing_attached(empty_order):
    flags = identify_attached_units(empty_order)
    assert len(flags) == 1
    assert flags[0].slice_id == "1B"


def test_empty_order_flags_missing_detached(empty_order):
    flags = identify_detached_units(empty_order)
    assert len(flags) == 1
    assert flags[0].slice_id == "1C"


def test_empty_order_flags_missing_direct_and_general_support_independently(empty_order):
    flags = identify_support_assets(empty_order)
    fields = {f.field for f in flags}
    assert "direct_support_assets" in fields
    assert "general_support_assets" in fields
    assert len(flags) == 2  # both flagged independently, not merged into one


def test_missing_only_general_support_still_flags_it(complete_order):
    """Direct support present, general support missing -- must still
    be flagged (they're independent, not an either/or check)."""
    complete_order.general_support_assets = []
    flags = identify_support_assets(complete_order)
    assert len(flags) == 1
    assert flags[0].field == "general_support_assets"
