"""Slice 1G test targets: doctrine template structure and capabilities."""

import pytest

from taskorg.doctrine.unit_templates import (
    UnknownCompanyTypeError,
    get_source,
    get_subordinate_structure,
    known_company_types,
)


def test_infantry_rifle_company_has_three_platoons_plus_mortar_section():
    structure = get_subordinate_structure("infantry_rifle_company")

    platoon_names = [u.name for u in structure if u.echelon == "platoon"]
    assert len(platoon_names) == 3

    section_names = [u.name for u in structure if u.echelon == "section"]
    assert "Mortar Section" in section_names
    assert "Company Headquarters Section" in section_names


def test_each_rifle_platoon_has_three_rifle_squads_and_a_weapons_squad():
    structure = get_subordinate_structure("infantry_rifle_company")
    platoons = [u for u in structure if u.echelon == "platoon"]

    for platoon in platoons:
        squad_names = [s.name for s in platoon.subordinates]
        assert len(squad_names) == 4
        assert "Weapons Squad" in squad_names
        assert sum("Rifle Squad" in n for n in squad_names) == 3


def test_weapons_squad_carries_machine_gun_capability():
    structure = get_subordinate_structure("infantry_rifle_company")
    platoon = next(u for u in structure if u.echelon == "platoon")
    weapons_squad = next(s for s in platoon.subordinates if s.name == "Weapons Squad")

    assert any("M240" in c for c in weapons_squad.capabilities)


def test_rifle_squad_carries_no_major_capability():
    """Individual weapons (rifles, SAWs, underslung launchers) are out
    of scope -- rifle squads shouldn't list a major capability."""
    structure = get_subordinate_structure("infantry_rifle_company")
    platoon = next(u for u in structure if u.echelon == "platoon")
    rifle_squad = next(s for s in platoon.subordinates if "Rifle Squad" in s.name)

    assert rifle_squad.capabilities == []


def test_mortar_squads_carry_mortar_capability():
    structure = get_subordinate_structure("infantry_rifle_company")
    mortar_section = next(u for u in structure if u.name == "Mortar Section")

    for squad in mortar_section.subordinates:
        assert any("mortar" in c.lower() for c in squad.capabilities)


def test_sbct_variant_has_different_platoon_capability_than_standard():
    ibct = get_subordinate_structure("infantry_rifle_company")
    sbct = get_subordinate_structure("sbct_infantry_rifle_company")

    ibct_platoon = next(u for u in ibct if u.echelon == "platoon")
    sbct_platoon = next(u for u in sbct if u.echelon == "platoon")

    ibct_caps = " ".join(ibct_platoon.capabilities)
    sbct_caps = " ".join(sbct_platoon.capabilities)

    assert "ISV" in ibct_caps
    assert "Stryker" in sbct_caps


def test_unknown_company_type_raises_clear_error():
    with pytest.raises(UnknownCompanyTypeError) as exc_info:
        get_subordinate_structure("tank_company")

    assert "infantry_rifle_company" in str(exc_info.value)


def test_known_company_types_lists_both_variants():
    types = known_company_types()
    assert "infantry_rifle_company" in types
    assert "sbct_infantry_rifle_company" in types


def test_get_source_returns_a_citation():
    source = get_source("infantry_rifle_company")
    assert "ATP 3-21.10" in source


def test_hhc_template_has_medical_mortar_scout_and_sniper_elements():
    structure = get_subordinate_structure("infantry_battalion_hhc")
    names = {u.name for u in structure}

    assert "Battalion Medical Platoon" in names
    assert "Battalion Mortar Platoon" in names
    assert "Battalion Scout Platoon" in names
    assert "Battalion Sniper Squad" in names
    # Must NOT look like a rifle company
    assert "1st Rifle Platoon" not in names


def test_hhc_mortar_platoon_has_four_squads():
    structure = get_subordinate_structure("infantry_battalion_hhc")
    mortar_platoon = next(u for u in structure if u.name == "Battalion Mortar Platoon")
    mortar_squads = [s for s in mortar_platoon.subordinates if "Mortar Squad" in s.name]
    assert len(mortar_squads) == 4


def test_hhc_sniper_squad_has_three_teams_and_weapon_counts():
    structure = get_subordinate_structure("infantry_battalion_hhc")
    sniper_squad = next(u for u in structure if u.name == "Battalion Sniper Squad")

    assert len(sniper_squad.subordinates) == 3
    assert any("3x long-range sniper rifle" in c for c in sniper_squad.capabilities)
    assert any("3x standard sniper rifle" in c for c in sniper_squad.capabilities)


def test_armor_company_has_three_tank_platoons():
    structure = get_subordinate_structure("armor_company")
    platoon_names = [u.name for u in structure if u.echelon == "platoon"]
    assert len(platoon_names) == 3
    assert all("Tank Platoon" in name for name in platoon_names)


def test_armor_company_hq_has_two_tanks_confirmed():
    structure = get_subordinate_structure("armor_company")
    hq = next(u for u in structure if u.name == "Company Headquarters")
    assert any("2x M1-series Abrams tank" in c for c in hq.capabilities)


def test_mechanized_infantry_company_has_three_ifv_platoons():
    structure = get_subordinate_structure("mechanized_infantry_company")
    platoon_names = [u.name for u in structure if u.echelon == "platoon"]
    assert len(platoon_names) == 3
    assert all("IFV Platoon" in name for name in platoon_names)


def test_armor_and_mech_platoon_vehicle_quantity_is_marked_unspecified():
    """Honest gap: ATP 3-90.1 Ch.1 Sec.II gives company-level HQ vehicle
    counts but not per-platoon counts -- this must be stated, not
    silently guessed at a commonly-known number."""
    armor = get_subordinate_structure("armor_company")
    tank_platoon = next(u for u in armor if u.echelon == "platoon")
    assert any("quantity not specified" in c for c in tank_platoon.capabilities)

    mech = get_subordinate_structure("mechanized_infantry_company")
    ifv_platoon = next(u for u in mech if u.echelon == "platoon")
    assert any("quantity not specified" in c for c in ifv_platoon.capabilities)
