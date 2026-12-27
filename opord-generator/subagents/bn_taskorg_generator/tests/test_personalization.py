"""Slice 1K test targets (assembly, drawing on Slices 1B/1D/1G):
- requesting a known company returns only its own organic entry plus
  elements attributed to it
- elements attributed to a different company are excluded
- unattributed elements produce a warning, not silent inclusion/drop
- requesting an unknown company raises a clear, catchable error
- command relationship (OPCON/TACON/ADCON) carries through to the
  scoped result
- direct support and general support are scoped independently
- detachments FROM the requesting company are explicitly labeled
"""

import pytest

from taskorg.generation.personalize import UnknownCompanyError, generate_company_task_org_for


def test_scoped_org_includes_only_requested_companys_organic_entry(multi_company_order):
    task_org = generate_company_task_org_for(multi_company_order, "A/1-23 IN")

    assert len(task_org.organic) == 1
    assert task_org.organic[0].name == "A/1-23 IN"


def test_scoped_org_includes_attachments_for_requested_company(multi_company_order):
    task_org = generate_company_task_org_for(multi_company_order, "A/1-23 IN")

    attached_names = {u.name for u in task_org.attached}
    assert "1st PLT, D/1-23 AR" in attached_names


def test_scoped_org_excludes_other_companys_attachments(multi_company_order):
    task_org = generate_company_task_org_for(multi_company_order, "A/1-23 IN")

    attached_names = {u.name for u in task_org.attached}
    assert "Engineer Squad, 12th EN" not in attached_names  # attributed to B/1-23 IN


def test_scoped_attachment_keeps_its_command_relationship(multi_company_order):
    """Slice 1B: OPCON/TACON/ADCON must survive scoping, not get dropped."""
    task_org = generate_company_task_org_for(multi_company_order, "A/1-23 IN")

    unit = next(u for u in task_org.attached if u.name == "1st PLT, D/1-23 AR")
    assert unit.command_relationship == "OPCON"

    task_org_b = generate_company_task_org_for(multi_company_order, "B/1-23 IN")
    unit_b = next(u for u in task_org_b.attached if u.name == "Engineer Squad, 12th EN")
    assert unit_b.command_relationship == "TACON"


def test_scoped_attachment_gets_typical_capabilities_without_confirmed_ones(multi_company_order):
    """Slice 1H: the Engineer Squad fixture has no explicit capability
    note in the order (capabilities == []), but assembly should still
    annotate it with common-knowledge typical capabilities, kept
    strictly separate from the (empty) confirmed list."""
    task_org_b = generate_company_task_org_for(multi_company_order, "B/1-23 IN")
    engineer = next(u for u in task_org_b.attached if u.name == "Engineer Squad, 12th EN")

    assert engineer.capabilities == []  # nothing confirmed in the order
    assert engineer.typical_capabilities != []  # but common knowledge still applies
    assert any("breach" in c.lower() or "demolition" in c.lower() for c in engineer.typical_capabilities)


def test_typical_capabilities_do_not_mutate_the_original_order(multi_company_order):
    """Regression guard: annotating a scoped copy with typical
    capabilities must not leak back into the shared BNOrder, which
    could affect a second company's task org generated from the same
    order object."""
    generate_company_task_org_for(multi_company_order, "B/1-23 IN")

    original_engineer = next(
        u for u in multi_company_order.attached_units if u.name == "Engineer Squad, 12th EN"
    )
    assert original_engineer.typical_capabilities == []


def test_scoped_org_includes_direct_support_for_requested_company(multi_company_order):
    task_org = generate_company_task_org_for(multi_company_order, "A/1-23 IN")

    support_names = {u.name for u in task_org.direct_support}
    assert "Forward Support Team 2" in support_names


def test_scoped_org_includes_general_support_for_requested_company(multi_company_order):
    task_org = generate_company_task_org_for(multi_company_order, "A/1-23 IN")

    general_names = {u.name for u in task_org.general_support}
    assert "Scout Platoon, HHC/1-23 IN" in general_names


def test_general_support_does_not_leak_into_direct_support(multi_company_order):
    task_org = generate_company_task_org_for(multi_company_order, "A/1-23 IN")

    direct_names = {u.name for u in task_org.direct_support}
    assert "Scout Platoon, HHC/1-23 IN" not in direct_names


def test_habitual_tag_survives_scoping(multi_company_order):
    """is_habitual is a descriptive tag on the unit, not a category --
    it must survive scoping the same way command_relationship does."""
    task_org = generate_company_task_org_for(multi_company_order, "A/1-23 IN")

    scout = next(u for u in task_org.general_support if u.name == "Scout Platoon, HHC/1-23 IN")
    assert scout.is_habitual is True


def test_scoped_org_excludes_unattributed_elements_from_lists(multi_company_order):
    task_org = generate_company_task_org_for(multi_company_order, "A/1-23 IN")

    all_names = {
        u.name
        for u in task_org.organic + task_org.attached + task_org.detached
        + task_org.direct_support + task_org.general_support
    }
    assert "Mystery Element" not in all_names


def test_unattributed_elements_produce_a_warning(multi_company_order):
    task_org = generate_company_task_org_for(multi_company_order, "A/1-23 IN")

    assert any("Mystery Element" in w for w in task_org.warnings)


def _battalion_attributed_order():
    """Mirrors the real Tomahawk Strike order: support assets are
    attributed to the BATTALION ('DS to 4-23'), not to any company.
    parent_unit is therefore non-empty but matches no organic unit.
    """
    from taskorg.models import BNOrder, Unit, UnitRelationship

    return BNOrder(
        raw_text="...",
        organic_units=[
            Unit(name="A/4-23", relationship=UnitRelationship.ORGANIC),
            Unit(name="B/4-23", relationship=UnitRelationship.ORGANIC),
        ],
        direct_support_assets=[
            Unit(
                name="A/3-19 FA (M119 105mm Howitzer)",
                relationship=UnitRelationship.DIRECT_SUPPORT,
                parent_unit="4-23",
            ),
        ],
        general_support_assets=[
            Unit(name="FWD SPT FSC", relationship=UnitRelationship.GENERAL_SUPPORT, parent_unit="4-23"),
        ],
    )


def test_battalion_attributed_asset_is_not_silently_dropped():
    """Regression, real-order bug: an asset with a non-empty parent_unit
    that matches no organic company was scoped out by _scope_to_company
    AND skipped by the unattributed check, so it vanished from every
    company's output with zero warning -- a direct violation of this
    project's 'never silently drop' rule."""
    task_org = generate_company_task_org_for(_battalion_attributed_order(), "A/4-23")

    assert any("A/3-19 FA" in w for w in task_org.warnings), (
        "Battalion-attributed DS asset disappeared without a warning"
    )


def test_battalion_attributed_warning_names_the_unrecognized_parent():
    """'Attributed to the battalion' is materially different information
    for a commander than 'attributed to nothing' -- the warning has to
    say which parent it claimed."""
    task_org = generate_company_task_org_for(_battalion_attributed_order(), "A/4-23")

    assert any("A/3-19 FA" in w and "4-23" in w for w in task_org.warnings)


def test_battalion_attributed_general_support_also_warns():
    """Both support categories, not just direct support."""
    task_org = generate_company_task_org_for(_battalion_attributed_order(), "A/4-23")

    assert any("FWD SPT FSC" in w for w in task_org.warnings)


def test_battalion_attributed_asset_stays_out_of_scoped_lists():
    """Warned about, but still not silently *included* in one company's
    task org -- the BN order didn't say it belongs to A."""
    task_org = generate_company_task_org_for(_battalion_attributed_order(), "A/4-23")

    scoped_names = {
        u.name
        for u in task_org.attached + task_org.detached
        + task_org.direct_support + task_org.general_support
    }
    assert "A/3-19 FA (M119 105mm Howitzer)" not in scoped_names
    assert "FWD SPT FSC" not in scoped_names


def test_element_attributed_to_a_different_known_company_does_not_warn(multi_company_order):
    """Guard against over-warning: an element correctly attributed to
    another organic company is scoped out on purpose, not lost. It must
    NOT be reported as unattributed."""
    task_org = generate_company_task_org_for(multi_company_order, "A/1-23 IN")

    assert not any("Engineer Squad, 12th EN" in w for w in task_org.warnings), (
        "An element belonging to B/1-23 IN is correctly scoped out, not missing"
    )


def test_own_unit_detachment_is_explicitly_labeled(multi_company_order):
    """Slice 1K: B/1-23 IN has an element detached from it -- this must
    be stated explicitly, not just appear as a neutral list entry."""
    task_org_b = generate_company_task_org_for(multi_company_order, "B/1-23 IN")

    assert task_org_b.detached  # still present in the structured list
    assert any(
        "DETACHED FROM" in w and "B/1-23 IN" in w for w in task_org_b.warnings
    ), "Detachment from own command must be called out explicitly, not left implicit"


def test_company_with_no_detachment_gets_no_detachment_warning(multi_company_order):
    task_org_a = generate_company_task_org_for(multi_company_order, "A/1-23 IN")

    assert not any("DETACHED FROM" in w for w in task_org_a.warnings)


def test_different_company_gets_different_scope(multi_company_order):
    task_org_b = generate_company_task_org_for(multi_company_order, "B/1-23 IN")

    attached_names = {u.name for u in task_org_b.attached}
    detached_names = {u.name for u in task_org_b.detached}
    assert "Engineer Squad, 12th EN" in attached_names
    assert "3rd PLT, B/1-23 IN" in detached_names
    assert "1st PLT, D/1-23 AR" not in attached_names  # that one belongs to A


def test_unknown_company_raises_clear_error(multi_company_order):
    with pytest.raises(UnknownCompanyError) as exc_info:
        generate_company_task_org_for(multi_company_order, "Z/9-99 IN")

    assert "A/1-23 IN" in str(exc_info.value)
    assert "B/1-23 IN" in str(exc_info.value)


def test_company_lookup_is_case_insensitive(multi_company_order):
    task_org = generate_company_task_org_for(multi_company_order, "a/1-23 in")
    assert task_org.organic[0].name == "A/1-23 IN"


def test_default_company_type_includes_subordinate_structure(multi_company_order):
    """Slice 1G: personalized task org includes doctrinal structure by default."""
    task_org = generate_company_task_org_for(multi_company_order, "A/1-23 IN")

    assert task_org.subordinate_structure
    assert task_org.company_type == "infantry_rifle_company"
    platoon_names = [u.name for u in task_org.subordinate_structure if u.echelon == "platoon"]
    assert len(platoon_names) == 3


def test_explicit_company_type_is_honored(multi_company_order):
    task_org = generate_company_task_org_for(
        multi_company_order, "A/1-23 IN", company_type="sbct_infantry_rifle_company"
    )
    assert task_org.company_type == "sbct_infantry_rifle_company"


def test_unknown_company_type_raises_clear_error(multi_company_order):
    from taskorg.doctrine.unit_templates import UnknownCompanyTypeError

    with pytest.raises(UnknownCompanyTypeError):
        generate_company_task_org_for(multi_company_order, "A/1-23 IN", company_type="tank_company")


def test_hhc_gets_real_battalion_hhc_structure_not_line_company_template():
    """Slice 1G: an HHC must get the real HHC doctrine template (medical/
    mortar/scout platoons, sniper squad) -- NOT the line-company
    (rifle platoon) template, which would be actively wrong."""
    from taskorg.models import BNOrder, Unit, UnitRelationship

    order = BNOrder(
        raw_text="...",
        organic_units=[
            Unit(name="A/1-23 IN", relationship=UnitRelationship.ORGANIC),
            Unit(name="HHC/1-23 IN", relationship=UnitRelationship.ORGANIC),
        ],
    )

    task_org = generate_company_task_org_for(order, "HHC/1-23 IN")

    assert task_org.company_type == "infantry_battalion_hhc"
    platoon_names = {u.name for u in task_org.subordinate_structure}
    assert "Battalion Medical Platoon" in platoon_names
    assert "Battalion Mortar Platoon" in platoon_names
    assert "Battalion Scout Platoon" in platoon_names
    assert "Battalion Sniper Squad" in platoon_names
    # Must NOT contain rifle-company elements
    assert "1st Rifle Platoon" not in platoon_names
    assert not any(w for w in task_org.warnings if "no doctrinal" in w.lower())


def test_hhc_explicit_wrong_company_type_is_overridden_with_warning():
    """If a line-company type is explicitly requested for an HHC, it
    must be overridden to the HHC template (not silently -- a warning
    explains what happened and why)."""
    from taskorg.models import BNOrder, Unit, UnitRelationship

    order = BNOrder(
        raw_text="...",
        organic_units=[Unit(name="HHC/1-23 IN", relationship=UnitRelationship.ORGANIC)],
    )

    task_org = generate_company_task_org_for(order, "HHC/1-23 IN", company_type="infantry_rifle_company")

    assert task_org.company_type == "infantry_battalion_hhc"
    assert any("overridden" in w.lower() for w in task_org.warnings)


def test_line_company_still_gets_normal_structure_alongside_hhc_order():
    """Regression guard: adding the HHC auto-routing must not
    accidentally suppress the structure for an actual line company in
    the same order."""
    from taskorg.models import BNOrder, Unit, UnitRelationship

    order = BNOrder(
        raw_text="...",
        organic_units=[
            Unit(name="A/1-23 IN", relationship=UnitRelationship.ORGANIC),
            Unit(name="HHC/1-23 IN", relationship=UnitRelationship.ORGANIC),
        ],
    )

    task_org = generate_company_task_org_for(order, "A/1-23 IN")

    assert task_org.subordinate_structure != []
    assert task_org.company_type == "infantry_rifle_company"


def test_detached_unit_matching_a_squad_name_is_marked_in_structure(multi_company_order):
    """Slice 1G: a detached element whose name matches a doctrinal squad
    should be flagged on that squad, not left looking present."""
    multi_company_order.detached_units.append(_make_detached_weapons_squad())
    task_org = generate_company_task_org_for(multi_company_order, "B/1-23 IN")

    platoon = next(u for u in task_org.subordinate_structure if u.echelon == "platoon")
    weapons_squad = next(s for s in platoon.subordinates if s.name == "Weapons Squad")
    assert weapons_squad.notes is not None
    assert "DETACHED" in weapons_squad.notes


def test_ambiguous_squad_name_flags_all_candidates_not_a_guess(multi_company_order):
    """Known limitation, made explicit: every platoon has an
    identically-named 'Weapons Squad', and the BN order text alone
    doesn't say which platoon's. Rather than guess, ALL matching
    squads across all platoons get flagged so a human confirms which
    one it actually was."""
    multi_company_order.detached_units.append(_make_detached_weapons_squad())
    task_org = generate_company_task_org_for(multi_company_order, "B/1-23 IN")

    platoons = [u for u in task_org.subordinate_structure if u.echelon == "platoon"]
    flagged_weapons_squads = [
        s for p in platoons for s in p.subordinates
        if s.name == "Weapons Squad" and s.notes and "DETACHED" in s.notes
    ]
    assert len(flagged_weapons_squads) == len(platoons), (
        "Ambiguous match should flag every candidate for human review, not silently pick one"
    )


def _make_detached_weapons_squad():
    from taskorg.models import Unit, UnitRelationship

    return Unit(
        name="Weapons Squad, B/1-23 IN",
        relationship=UnitRelationship.DETACHED,
        parent_unit="B/1-23 IN",
    )
