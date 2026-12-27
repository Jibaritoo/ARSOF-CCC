"""Slice 1B test targets: command relationships carry doctrinal meaning.

Which relationship applies determines what the receiving unit is
actually responsible for. Rendering a bare acronym loses the entire
practical consequence -- the thing a company commander has to act on.

Definitions are as stated by the project SME (SOF CCC instructor).
"""

from taskorg.doctrine.command_relationships import describe_command_relationship
from taskorg.generation.text_generator import render_task_org_markdown
from taskorg.models import CompanyTaskOrg, Unit, UnitRelationship


def test_opcon_describes_mission_execution_authority():
    text = describe_command_relationship("OPCON").lower()
    assert "mission" in text
    assert "temporary" in text


def test_tacon_describes_tactical_movement_authority():
    text = describe_command_relationship("TACON").lower()
    assert "tactical" in text
    assert "movement" in text or "maneuver" in text


def test_adcon_describes_administrative_and_sustainment_authority():
    """The one a commander most needs to notice: ADCON means they own
    the element's readiness and sustainment."""
    text = describe_command_relationship("ADCON").lower()
    assert "administrative" in text or "logistic" in text
    assert "sustainment" in text or "readiness" in text


def test_plain_attached_is_not_given_an_invented_gloss():
    """The SME defined OPCON/TACON/ADCON. Inventing a fourth definition
    would merge a guess with cited fact -- forbidden by this project."""
    assert describe_command_relationship("ATTACHED") == ""


def test_unknown_or_absent_relationship_returns_empty_not_a_guess():
    assert describe_command_relationship(None) == ""
    assert describe_command_relationship("") == ""
    assert describe_command_relationship("SOMETHING_ELSE") == ""


def test_lookup_is_case_insensitive():
    assert describe_command_relationship("opcon") == describe_command_relationship("OPCON")


def _task_org_with(relationship):
    return CompanyTaskOrg(
        company_name="A/4-23",
        organic=[Unit(name="A/4-23", relationship=UnitRelationship.ORGANIC)],
        attached=[
            Unit(
                name="12 EN Squad 1/A",
                relationship=UnitRelationship.ATTACHED,
                command_relationship=relationship,
            )
        ],
        detached=[],
        direct_support=[],
    )


def test_rendered_output_states_the_responsibility_not_just_the_acronym():
    md = render_task_org_markdown(_task_org_with("ADCON"))

    assert "ADCON" in md
    lowered = md.lower()
    assert "sustainment" in lowered or "readiness" in lowered


def test_rendered_opcon_element_explains_mission_authority():
    md = render_task_org_markdown(_task_org_with("OPCON")).lower()
    assert "mission" in md


def test_rendered_plain_attached_shows_label_without_a_gloss():
    md = render_task_org_markdown(_task_org_with("ATTACHED"))
    assert "ATTACHED" in md
    assert "sustainment" not in md.lower()


def test_element_with_no_stated_relationship_renders_no_relationship_text():
    md = render_task_org_markdown(_task_org_with(None))
    assert "OPCON" not in md and "ADCON" not in md and "TACON" not in md


# --- a stated relationship must survive whichever block it sits under ---

ORDER_WITH_RELATIONSHIPS_IN_EVERY_BLOCK = """\
1. TASK ORGANIZATION

Organic: A/1-23 IN, B/1-23 IN

Attached:
- Engineer Squad: OPCON to A/1-23 IN

Detached:
- 3rd PLT, A/1-23 IN: TACON to B/1-23 IN

Direct Support:
- BTRY A, 1-14 FA: ADCON to A/1-23 IN
"""


def _extract():
    from taskorg.ingestion.extractor import extract_bn_order

    return extract_bn_order(ORDER_WITH_RELATIONSHIPS_IN_EVERY_BLOCK)


def test_attached_block_captures_command_relationship():
    order = _extract()
    assert order.attached_units[0].command_relationship == "OPCON"


def test_detached_block_captures_command_relationship():
    """An explicitly stated TACON must not be dropped just because the
    element sits under 'Detached:'."""
    order = _extract()
    assert order.detached_units[0].command_relationship == "TACON"


def test_support_block_captures_command_relationship():
    """Same for a support asset explicitly stated as ADCON."""
    order = _extract()
    assert order.direct_support_assets[0].command_relationship == "ADCON"


def test_support_verb_is_not_mistaken_for_a_command_relationship():
    """'DS to X' is a support relationship, not a command relationship
    -- it must leave command_relationship unset rather than inventing
    one."""
    from taskorg.ingestion.extractor import extract_bn_order

    order = extract_bn_order(
        "1. TASK ORGANIZATION\n\nOrganic: A/1-23 IN\n\n"
        "Direct Support:\n- BTRY A, 1-14 FA: DS to A/1-23 IN\n"
    )
    assert order.direct_support_assets[0].command_relationship is None
