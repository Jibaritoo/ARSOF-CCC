"""Slice 1E test targets: validate BN graphics contain all required
information; flag gaps or missing control measures."""

from taskorg.analysis.graphics import validate_graphics


def test_complete_order_has_no_graphics_flags(complete_order):
    assert validate_graphics(complete_order) == []


def test_empty_order_flags_missing_control_measures(empty_order):
    flags = validate_graphics(empty_order)
    assert len(flags) == 1
    assert flags[0].slice_id == "1E"
