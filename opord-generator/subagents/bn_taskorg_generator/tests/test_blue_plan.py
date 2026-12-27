"""Slice 4 test targets: Blue Plan, Paragraphs 2-5.

Fixture follows the real Tomahawk Strike order's pages 11-17.
"""

from opord.agents.blue_plan import generate
from opord.models import Paragraph, Tier

PAGES = {
    11: """2. (U) Mission. TF 4-23 IN (S) attacks to seize key government infrastructures in
downtown Fayetteville NLT 250000RJUN202X IOT restore the FPG to power.
3. (U) Execution.
(U) Commander's Intent.
(U) Expanded Purpose: To restore the legitimate and sovereign Provisional Government.
""",
    12: """(U) BN Concept. The purpose of this operation is to restore the FPG to power.
b. (U) Scheme of Maneuver.
(U) Phase 1. BN scouts cross the LD at H-18 and screen along PL PERSHING.
""",
    13: """f. (U) Scheme of Fires.
(U) We will use both lethal and non-lethal fires, CAS, and AAA.
j. (U) Tasks to Subordinate Units.
(U) A/4-23 IN (S) (ME)
1- 2nd in Order of Movement behind BN Scouts
2- Receive BN TAC at LD
7- Seize OBJ BEARS
8- Destroy ENY squad IVO Police Station (OBJ CUBS)
(U) B/4-23 IN (S) (SE1)
1- 3rd in Order of Movement
2- Seize OBJ COLTS
""",
    17: """4. (U) Sustainment.
(U)Refer to Annex F (Sustainment).
5. (U) Command and Signal.
a. (U) Command.
(1) (U) Location of Commander and Key Leaders.
(U) During Phase 1, the Command Group will be located at the BN TOC at ATK JETS.
""",
}


def _by_heading(sections, needle):
    return next((s for s in sections if needle.lower() in s.heading.lower()), None)


# --- the task actually addressed to this company ----------------------------


def test_the_battalions_tasks_to_this_company_are_extracted():
    """A 54-page order contains half a page addressed to you. Finding it
    is the most useful thing this agent does."""
    s = _by_heading(generate(PAGES, "A/4-23"), "Tasks to A/4-23")

    assert "Seize OBJ BEARS" in s.body
    assert s.tier is Tier.CONFIRMED
    assert any("13" in c for c in s.citations)


def test_another_companys_tasks_do_not_bleed_in():
    s = _by_heading(generate(PAGES, "A/4-23"), "Tasks to A/4-23")

    assert "OBJ COLTS" not in s.body, "that task belongs to B/4-23"


def test_a_different_company_gets_its_own_tasks():
    s = _by_heading(generate(PAGES, "B/4-23"), "Tasks to B/4-23")

    assert "OBJ COLTS" in s.body
    assert "OBJ BEARS" not in s.body


def test_an_unaddressed_company_is_flagged_rather_than_left_empty():
    s = _by_heading(generate(PAGES, "Z/9-99"), "Tasks to Z/9-99")

    assert s.tier is Tier.COMMANDER_INPUT
    assert any("not found" in w.lower() or "designation" in w.lower() for w in s.warnings)


# --- extracted battalion context --------------------------------------------


def test_battalion_mission_is_extracted_into_paragraph_two():
    s = _by_heading(generate(PAGES, "A/4-23"), "Battalion Mission")

    assert "seize key government infrastructures" in s.body
    assert s.paragraph is Paragraph.MISSION


def test_battalion_intent_and_concept_are_extracted_into_paragraph_three():
    sections = generate(PAGES, "A/4-23")

    intent = _by_heading(sections, "Battalion Commander's Intent")
    concept = _by_heading(sections, "Battalion Concept")
    assert intent.paragraph is Paragraph.EXECUTION
    assert "restore the FPG to power" in concept.body


def test_paragraph_five_is_extracted():
    s = _by_heading(generate(PAGES, "A/4-23"), "Command and Signal")

    assert "ATK JETS" in s.body
    assert s.paragraph is Paragraph.COMMAND_AND_SIGNAL


def test_a_cross_referenced_paragraph_is_flagged_not_treated_as_complete():
    """Para 4 says only 'Refer to Annex F'. Letting that look complete is
    how a student reaches the brief with an empty Paragraph 4."""
    s = _by_heading(generate(PAGES, "A/4-23"), "Sustainment")

    assert s.warnings
    assert any("cross-reference" in w.lower() for w in s.warnings)


# --- what the tool refuses to write -----------------------------------------


def test_company_mission_statement_is_drafted_as_a_proposal():
    """The SME asked for a draft rather than a blank checklist. It is
    RECOMMENDED -- a proposal to accept, modify or reject -- never
    confirmed fact, and it keeps its review checklist."""
    s = _by_heading(generate(PAGES, "A/4-23"), "Company Mission Statement")

    assert s.tier is Tier.RECOMMENDED
    assert "seize obj bears" in s.body.lower()
    assert "A/4-23" in s.body
    assert s.prompts, "a draft still has to be reviewed"
    assert any("proposal" in w.lower() for w in s.warnings)


def test_scheme_of_maneuver_is_drafted_from_the_battalion_task_list():
    """17 points, the heaviest block on the sheet. Drafted as a proposal
    by phasing the battalion's task list, which is already in execution
    order -- so phasing is arrangement, not invention."""
    s = _by_heading(generate(PAGES, "A/4-23"), "Scheme of Movement and Maneuver")

    assert s.tier is Tier.RECOMMENDED
    assert "Seize OBJ BEARS" in s.body
    assert s.body.index("Movement and passage") < s.body.index("Actions on the objective")
    assert any("17 points" in w for w in s.warnings)
    assert any("sosra" in p.lower() for p in s.prompts)


def test_a_proposal_states_what_it_could_not_derive():
    """Platoon task and purpose is not in the battalion order, so the
    draft must say so rather than inventing one."""
    s = _by_heading(generate(PAGES, "A/4-23"), "Scheme of Movement and Maneuver")

    assert any("platoon" in w.lower() for w in s.warnings)


def test_coa_statement_flags_its_required_sketch():
    s = _by_heading(generate(PAGES, "A/4-23"), "Course of Action Statement")

    assert any("-10" in w for w in s.warnings)


def test_company_intent_asks_for_purpose_key_tasks_and_end_state():
    s = _by_heading(generate(PAGES, "A/4-23"), "Company Commander's Intent")

    joined = " ".join(s.prompts).lower()
    assert "purpose" in joined and "key task" in joined and "end state" in joined


# --- shape -------------------------------------------------------------------


def test_all_four_paragraphs_are_produced():
    paras = {s.paragraph for s in generate(PAGES, "A/4-23")}

    assert paras == {Paragraph.MISSION, Paragraph.EXECUTION,
                     Paragraph.SUSTAINMENT, Paragraph.COMMAND_AND_SIGNAL}


def test_the_last_companys_tasks_stop_at_the_next_paragraph():
    pages = {1: "j. (U) Tasks to Subordinate Units.\n(U) A/9-99 IN (ME)\n1- Seize OBJ OAK\n"
                "4. (U) Sustainment.\n(U) Class I at the company trains.\n"}

    s = _by_heading(generate(pages, "A/9-99"), "Tasks to A/9-99")

    assert "Seize OBJ OAK" in s.body
    assert "Sustainment" not in s.body and "Class I" not in s.body
