"""Slice 2 test targets: General Situation, extracted from the BN order.

The fixture text is taken from the real Tomahawk Strike order's Para 1
(pages 6-7), shortened but structurally identical.
"""

from opord.agents.general_situation import OAKOC_ASPECTS, generate
from opord.models import Paragraph, Tier

PAGES = {
    6: """1.(U) Situation.
a.(U) Area of Interest. Refer to Annex B (Intelligence). The FRA can reinforce its units
in downtown Fayetteville within 10-15 minutes using a motorized reserves platoon.
b. (U) Area of Operations. The 4-23 IN (S) AO includes the land areas of downtown
Fayetteville from ATK JETS (17S PU 878 894) to PL EISENHOWER (17S PU 945 778).
(1) (U) Terrain. Refer to Annex B (Intelligence).
Obstacles: The enemy will employ 10' - 15' concrete walls around the occupied structures.
Avenues of Approach: All avenues of approach consist of streets running north to south.
Key terrains: The Police station (KT1), the Courthouse (KT2) are key infrastructures.
Observation and Fields of Fires: Super-surfaces provide excellent 360 degrees observation.
""",
    7: """Cover and Concealment: The urban terrain provides excellent concealment.
(2) (U) Weather. Expect daily high temperatures near 90 degrees Fahrenheit.
Weather Data
Date TEMP HUM BMNT EENT SR SS MR MS Illum
D-2 74 /91 73% 0530 1900 0628 1930 2000 0330 80%
D-1 76 /90 71% 0531 1858 0629 1931 1958 0328 70%
DDay 81 /93 77% 0532 1857 0630 1932 1957 0327 75%
c. (U) Enemy Forces.
General Enemy Situation.
(U) Six hours ago, the Fayetteville Renegade Army (FRA) conducted a well-coordinated attack.
(U) ENY Disposition (2 Levels Up). One ENY BN, the ME, disrupts IVO Fayetteville.
(U) ENY Disposition (1 Level Up). A company-sized element defends the Courthouse.
""",
}


def _by_heading(sections, needle):
    return next((s for s in sections if needle.lower() in s.heading.lower()), None)


# --- extraction with citations ----------------------------------------------


def test_area_of_operations_is_extracted_and_cited():
    s = _by_heading(generate(PAGES), "Area of Operations")

    assert s is not None
    assert "ATK JETS" in s.body
    assert s.tier is Tier.CONFIRMED
    assert any("6" in c for c in s.citations)


def test_area_of_interest_is_extracted_separately_from_area_of_operations():
    sections = generate(PAGES)
    ai = _by_heading(sections, "Area of Interest")
    ao = _by_heading(sections, "Area of Operations")

    assert ai is not None and ao is not None
    assert "reinforce" in ai.body
    assert "reinforce" not in ao.body


def test_all_five_oakoc_aspects_are_extracted_separately():
    """The grade sheet marks each aspect. Merging them into one terrain
    blob would lose four of the five."""
    sections = generate(PAGES)

    for aspect in OAKOC_ASPECTS:
        s = _by_heading(sections, aspect)
        assert s is not None, f"{aspect} missing"
        assert s.body.strip(), f"{aspect} extracted empty"


def test_oakoc_aspects_do_not_bleed_into_each_other():
    sections = generate(PAGES)

    obstacles = _by_heading(sections, "Obstacles")
    assert "concrete walls" in obstacles.body
    assert "Avenues of Approach" not in obstacles.body


def test_a_missing_oakoc_aspect_is_reported_not_silently_omitted():
    pages = {6: "Obstacles: Concrete walls.\nKey terrains: The Police station.\n"}

    sections = generate(pages)
    cc = _by_heading(sections, "Cover and Concealment")

    assert cc is not None, "the sheet marks all five, so a gap must still appear"
    assert cc.warnings, "an unstated aspect must carry a warning"


# --- weather -----------------------------------------------------------------


def test_weather_table_parses_one_row_per_day():
    s = _by_heading(generate(PAGES), "Weather")

    assert "D-2" in s.body and "DDay" in s.body
    assert "BMNT" in s.body and "EENT" in s.body


# --- analysis is the student's ----------------------------------------------


def test_terrain_sections_prompt_for_effects_rather_than_generating_them():
    """Description is in the order; effects and deductions are the
    student's analysis."""
    s = _by_heading(generate(PAGES), "Obstacles")

    joined = " ".join(s.prompts).lower()
    assert "effect" in joined
    assert "deduction" in joined


# --- enemy -------------------------------------------------------------------


def test_enemy_disposition_two_up_and_one_up_are_separate_sections():
    sections = generate(PAGES)

    two = _by_heading(sections, "2 Levels Up")
    one = _by_heading(sections, "1 Level Up")
    assert two is not None and one is not None
    assert two.body != one.body


# --- area of influence depends on task organization --------------------------


def test_area_of_influence_states_its_dependency_when_task_org_is_absent():
    s = _by_heading(generate(PAGES), "Area of Influence")

    assert s is not None
    assert s.tier is not Tier.CONFIRMED
    assert "task organization" in (s.body + " ".join(s.warnings)).lower()


def test_area_of_influence_uses_task_org_capabilities_when_present():
    s = _by_heading(generate(PAGES, task_org_units=["1x 120mm Mortar Section", "A/3-19 FA"]),
                    "Area of Influence")

    assert "120mm" in s.body or "3-19 FA" in s.body


# --- shape -------------------------------------------------------------------


def test_everything_lands_in_paragraph_one():
    for s in generate(PAGES):
        assert s.paragraph is Paragraph.SITUATION


def test_classification_banners_do_not_leak_into_extracted_bodies():
    """A block spanning a page break swallows the banner and page number
    sitting between the pages. Those are furniture, not content."""
    pages = {
        7: "Key terrains: The Police station (KT1).\n2\nUNCLASSIFIED / FOR TRAINING ONLY\n",
        8: "UNCLASSIFIED / FOR TRAINING ONLY\nand the Courthouse (KT2).\n",
    }

    s = _by_heading(generate(pages), "Key Terrain")

    assert "Police station" in s.body
    assert "Courthouse" in s.body
    assert "UNCLASSIFIED" not in s.body
