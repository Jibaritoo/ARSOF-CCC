"""Slice 1A test targets: validate BN order contains all required
information; flag missing elements."""

from taskorg.analysis.validator import validate_bn_order


def test_complete_order_has_no_flags(complete_order):
    assert validate_bn_order(complete_order) == []


def test_missing_task_org_line_is_flagged(empty_order):
    flags = validate_bn_order(empty_order)
    fields = {f.field for f in flags}
    assert "task_org_line" in fields


def test_missing_organic_units_is_flagged(empty_order):
    flags = validate_bn_order(empty_order)
    fields = {f.field for f in flags}
    assert "organic_units" in fields
