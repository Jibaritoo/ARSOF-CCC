import pytest

from taskorg.models import BNOrder, GraphicControlMeasure, Unit, UnitRelationship


@pytest.fixture
def complete_order() -> BNOrder:
    return BNOrder(
        raw_text="...",
        task_org_line_present=True,
        organic_units=[Unit(name="A/1-23 IN", relationship=UnitRelationship.ORGANIC)],
        attached_units=[
            Unit(
                name="1st PLT, D/1-23 AR",
                relationship=UnitRelationship.ATTACHED,
                command_relationship="OPCON",
            )
        ],
        detached_units=[Unit(name="3rd PLT, B/1-23 IN", relationship=UnitRelationship.DETACHED)],
        direct_support_assets=[Unit(name="BTRY A, 1-14 FA", relationship=UnitRelationship.DIRECT_SUPPORT)],
        general_support_assets=[Unit(name="Scout PLT, HHC/1-23 IN", relationship=UnitRelationship.GENERAL_SUPPORT, is_habitual=True)],
        control_measures=[GraphicControlMeasure(name="PL Amber")],
    )


@pytest.fixture
def multi_company_order() -> BNOrder:
    """Two companies, each with distinct attributed attachments/support,
    plus one unattributed element -- for testing Slice 1K scoping."""
    return BNOrder(
        raw_text="...",
        task_org_line_present=True,
        organic_units=[
            Unit(name="A/1-23 IN", relationship=UnitRelationship.ORGANIC),
            Unit(name="B/1-23 IN", relationship=UnitRelationship.ORGANIC),
        ],
        attached_units=[
            Unit(
                name="1st PLT, D/1-23 AR",
                relationship=UnitRelationship.ATTACHED,
                parent_unit="A/1-23 IN",
                command_relationship="OPCON",
            ),
            Unit(
                name="Engineer Squad, 12th EN",
                relationship=UnitRelationship.ATTACHED,
                parent_unit="B/1-23 IN",
                command_relationship="TACON",
            ),
        ],
        detached_units=[
            Unit(name="3rd PLT, B/1-23 IN", relationship=UnitRelationship.DETACHED, parent_unit="B/1-23 IN"),
        ],
        direct_support_assets=[
            Unit(name="Forward Support Team 2", relationship=UnitRelationship.DIRECT_SUPPORT, parent_unit="A/1-23 IN"),
            Unit(name="Mystery Element", relationship=UnitRelationship.DIRECT_SUPPORT),  # unattributed
        ],
        general_support_assets=[
            Unit(name="Scout Platoon, HHC/1-23 IN", relationship=UnitRelationship.GENERAL_SUPPORT, parent_unit="A/1-23 IN", is_habitual=True),
        ],
        control_measures=[GraphicControlMeasure(name="PL Amber")],
    )


@pytest.fixture
def empty_order() -> BNOrder:
    return BNOrder(raw_text="No relevant content here.")
