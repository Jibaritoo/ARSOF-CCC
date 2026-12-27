"""Test targets for drafted proposals.

The SME asked for drafts rather than blank checklists. These pin that a
proposal is derived from extracted material, never invented, and that a
field with no source says so instead of being filled with plausible
prose.
"""

from opord.agents.proposals import (
    coa_statement,
    commanders_intent,
    hvtl,
    mission_statement,
    scheme_of_maneuver,
)

TASKS = """1- 2nd in Order of Movement behind BN Scouts
2- Receive BN TAC at LD
3- Integrate NCSF into operations
4- Move along DOA YELLOW
5- Link up with 2-504 IN BN at CP 1
6- As the moving unit, conduct FPOL with 2-504th along LANE DEMON onto AO
CHICAGO
7- Seize OBJ BEARS
8- Destroy ENY squad IVO Police Station (OBJ CUBS)
9- Establish LANE PLUM and LANE VIOLET
10- As the stationary unit, conduct FPOL with B/4-23 along LANE PLUM
"""

BN_MISSION = ("TF 4-23 IN (S) attacks to seize key government infrastructures in downtown "
              "Fayetteville (17S PU 9313 8105) NLT 250000RJUN202X in order to restore the FPG "
              "to power and prevent the FRA from influencing west of their FLOT.")

BN_INTENT = """(U) Expanded Purpose: To restore the legitimate government.
(U) Key Tasks:
1. Seize key terrain
(U) End State: NCSF, with US support, controls key infrastructure.
"""


# --- mission statement -------------------------------------------------------


def test_mission_statement_assembles_the_five_ws_from_the_order():
    d = mission_statement("A/4-23 IN (S)", TASKS, BN_MISSION, role="ME")

    assert "A/4-23 IN (S)" in d.text          # WHO
    assert "seize obj bears" in d.text.lower()  # WHAT
    assert "250000RJUN202X" in d.text         # WHEN
    assert "restore the FPG to power" in d.text  # WHY


def test_mission_statement_is_one_sentence():
    d = mission_statement("A/4-23 IN (S)", TASKS, BN_MISSION, role="ME")

    assert d.text.count(".") == 1 and d.text.endswith(".")


def test_mission_statement_picks_the_first_tactical_task_not_a_movement_task():
    """A battalion lists tasks in execution order; the essential task is
    the first with a doctrinal tactical verb, not 'Move along DOA'."""
    d = mission_statement("A/4-23", TASKS, BN_MISSION)

    assert "seize obj bears" in d.text.lower()
    assert "Order of Movement" not in d.text


def test_mission_statement_names_a_missing_field_instead_of_inventing_it():
    d = mission_statement("A/4-23", TASKS, "TF 4-23 attacks to seize infrastructure.")

    assert "[PURPOSE]" in d.text
    assert any("in-order-to" in g for g in d.gaps)


def test_mission_statement_reports_what_it_derived_from():
    d = mission_statement("A/4-23", TASKS, BN_MISSION)

    assert d.sources


# --- commander's intent ------------------------------------------------------


def test_intent_takes_key_tasks_from_the_tactical_tasks():
    d = commanders_intent(TASKS, BN_INTENT, BN_MISSION)

    assert "Seize OBJ BEARS" in d.text
    assert "Destroy ENY squad" in d.text
    assert "Order of Movement" not in d.text


def test_intent_carries_the_battalion_end_state_through():
    d = commanders_intent(TASKS, BN_INTENT, BN_MISSION)

    assert "controls key infrastructure" in d.text


# --- scheme of maneuver ------------------------------------------------------


def test_scheme_phases_the_battalion_task_list_in_its_stated_order():
    """The battalion lists tasks in execution order, so phasing is
    arrangement rather than invention."""
    d = scheme_of_maneuver(TASKS, role="ME")

    movement = d.text.index("Movement and passage")
    objective = d.text.index("Actions on the objective")
    consolidation = d.text.index("Consolidation")
    assert movement < objective < consolidation
    assert d.text.index("Move along DOA YELLOW") < d.text.index("Seize OBJ BEARS")


def test_scheme_states_what_it_cannot_derive():
    """Platoon task and purpose is not in the battalion order."""
    d = scheme_of_maneuver(TASKS)

    joined = " ".join(d.gaps).lower()
    assert "platoon" in joined
    assert "sosra" in joined


def test_scheme_with_no_tasks_says_so_rather_than_fabricating_phases():
    d = scheme_of_maneuver("")

    assert "No battalion task list" in d.text


# --- COA statement -----------------------------------------------------------


def test_coa_proposes_the_decisive_point_and_flags_the_rest():
    d = coa_statement(TASKS, BN_MISSION, role="ME")

    assert "Seize OBJ BEARS" in d.text
    assert "This company is the ME." in d.text
    assert any("form of maneuver" in g.lower() for g in d.gaps)


# --- HVTL --------------------------------------------------------------------


def test_hvtl_only_lists_systems_the_order_names():
    composition = "Each squad possesses at least one RPG and one PKM. Three 82mm mortar tubes."

    d = hvtl(composition, "The ENY will conduct an area defense.")

    assert "mortar" in d.text.lower()
    assert "RPG" in d.text
    assert "jammer" not in d.text.lower(), "nothing in the composition mentions EW"


def test_hvtl_with_no_named_systems_says_so():
    d = hvtl("The enemy is present.", "")

    assert "No enemy systems named" in d.text


def test_hvtl_leaves_the_ranking_to_the_student():
    d = hvtl("Three 82mm mortar tubes and IED teams.", "")

    assert any("rank" in g.lower() for g in d.gaps)


# --- grid location alongside the objective ----------------------------------

from opord.agents.proposals import control_measure_grids

AO_TEXT = """b. (U) Area of Operations. The 4-23 IN (S) AO includes downtown
Fayetteville from ATK JETS (17S PU 878 894) to PL EISENHOWER (17S PU 945 778).
Those objectives are OBJ BEARS (17S PU 9369 8074), OBJ CUBS (17S PU 9290 8109),
OBJ COLTS (17S PU
9285 8027) and OBJ RAMS (17S PU 9422 7883).
"""


def test_grids_are_read_for_each_control_measure():
    grids = control_measure_grids(AO_TEXT)

    assert grids["OBJ BEARS"] == "17S PU 9369 8074"
    assert grids["ATK JETS"] == "17S PU 878 894"


def test_a_grid_wrapped_across_a_line_break_is_still_read():
    """On the real order OBJ COLTS reads '17S PU\n9285 8027'."""
    grids = control_measure_grids(AO_TEXT)

    assert grids["OBJ COLTS"] == "17S PU 9285 8027"


def test_mission_statement_states_the_grid_beside_the_objective():
    """A mission statement names WHERE, and a grid is how an order
    states it."""
    d = mission_statement("A/4-23", TASKS, BN_MISSION, role="ME",
                          grids=control_measure_grids(AO_TEXT))

    assert "OBJ BEARS (17S PU 9369 8074)" in d.text
    assert any("grid" in s.lower() for s in d.sources)


def test_mission_statement_flags_an_objective_with_no_stated_grid():
    d = mission_statement("A/4-23", TASKS, BN_MISSION, role="ME", grids={})

    assert "OBJ BEARS" in d.text
    assert any("no grid" in g.lower() for g in d.gaps)
