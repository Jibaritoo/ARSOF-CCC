"""Slice 8 test targets: the plan holds the judgment, the drawing holds none.

The order text below is fictional. Real orders stay out of the repository.
"""

from dataclasses import replace

from pptx import Presentation

from opord.agents.threat_sketch import build_threat_plan
from opord.graphics.coa_plan import CoaPlan
from opord.graphics.coa_sketch import render_coa_sketch
from taskorg.ingestion.execution_matrix import enemy_row

PAGES = {
    6: """a.(U) Area of Interest. The enemy can reinforce its units
in downtown within 10-15 minutes using a motorized reserves platoon located at the
Millbrook Airfield. OBJ OAK (17S PU 4369 3074), OBJ ELM (17S PU 4290 3109),
OBJ ASH (17S PU 4285 3027) and OBJ FIR (17S PU 4422 2883).
""",
    8: """Finally, the enemy can reinforce any of its strong points with a 15-20-man
platoon from the Millbrook Airfield within 20-30 minutes after notification.
""",
    10: """(4) Enemy Most Probable Course of Action. (See Exhibit 3).
(U) The purpose of the ENY\u2019s operation is to maintain control of the valley. The ENY will
accomplish this by conducting an area defense anchored around strong points IVO of the Radio
tower and the Granary. The ENY\u2019s
decisive point is the retention of the town center (radio tower and granary). This
is decisive because it prevents coalition forces from reinstating the council. One
Rebel platoon (+), the ME, retains the radio tower and granary IOT maintain control of
the valley. A second platoon, SE1, retains IVO Water Treatment (WT) building
IOT Protect ME\u2019s southeastern flank. A third platoon, SE2, retains IVO the Rail Yards IOT
Protect ME\u2019s southwestern flank.
d. (U) Friendly Forces.
""",
    12: """A/9-99 IN seizes the Granary (OBJ OAK). B/9-99 IN seizes Rail
Yards (OBJ ASH). C/9-99 IN seizes the Water Treatment Office (OBJ FIR).
8- Destroy ENY squad IVO Radio Tower (OBJ ELM)
""",
}
TABLE = [["EVENT", "Phase I: Planning", "Phase 2: Movement", "Phase 3: Seizure", "Phase 4: Clear"],
         ["Enemy", "Improving its BPs/ Conducting Counter-\nRecon", "Emplacing IEDs", "Defending",
          "Retrograding to reorganize into an\nInsurgency"]]


def _plan(**kw) -> CoaPlan:
    return build_threat_plan(PAGES, enemy_phases=(enemy_row(TABLE), 40), **kw)


def test_platoons_carry_their_task_purpose_and_place():
    plan = _plan()
    assert [(u.role, u.echelon, u.task) for u in plan.units] == [
        ("ME", "platoon", "retain"), ("SE1", "platoon", "retain"), ("SE2", "platoon", "retain")]
    me, se1, se2 = plan.units
    assert me.reinforced and not se1.reinforced
    assert me.sites == ["Radio Tower", "Granary"]
    assert "southeastern" in se1.purpose
    assert plan.form == "area defense"
    assert "town center" in plan.decisive_point
    assert plan.check() == []


def test_supporting_efforts_sit_on_the_flank_they_protect():
    me, se1, se2 = _plan().units
    assert se1.x > me.x and se1.y > me.y      # y runs down the page: south
    assert se2.x < me.x and se2.y > me.y


def test_a_flank_that_disagrees_with_the_grids_is_flagged():
    pages = dict(PAGES)
    pages[10] = pages[10].replace("southeastern", "northwestern")
    plan = build_threat_plan(pages, enemy_phases=(enemy_row(TABLE), 40))
    assert any("SE1" in n and "grid" in n for n in plan.notes)


def test_conflicting_reinforcement_times_are_both_kept_and_flagged():
    plan = _plan()
    assert "10-15" in plan.reserve.timing and "20-30" in plan.reserve.timing
    assert any("page 6" in n and "page 8" in n for n in plan.notes)


def test_phases_come_from_the_enemy_row_with_wrapped_words_rejoined():
    phases = _plan().phases
    assert [p.number for p in phases] == [1, 2, 3]
    assert phases[0].action == "Improving its BPs/ Conducting Counter-Recon"
    assert phases[2].source == "BN OPORD, page 40"


def test_the_threat_folds_the_four_friendly_phases_into_three():
    plan = _plan()
    active = plan.phases[1]
    assert active.action == "Emplacing IEDs; then Defending"
    assert active.friendly_phases == "2 and 3"
    assert "Retrograding" in plan.phases[2].action
    assert plan.decisive_phase == 2


def test_without_a_matrix_the_phases_say_they_are_not_stated():
    plan = build_threat_plan(PAGES)
    assert len(plan.phases) == 3
    assert all("not stated" in p.action.lower() for p in plan.phases)


def test_no_enemy_coa_means_no_sketch():
    assert build_threat_plan({1: "1. (U) Situation. Enemy forces are present."}) is None


def test_a_plan_needs_exactly_one_main_effort():
    plan = _plan()
    plan.units[1] = replace(plan.units[1], role="ME")
    assert any("main effort" in p for p in plan.check())


def test_a_unit_without_a_purpose_is_a_problem():
    plan = _plan()
    plan.units[1] = replace(plan.units[1], purpose="")
    assert any("SE1" in p and "purpose" in p for p in plan.check())


def test_two_levels_down_needs_a_reason():
    plan = _plan()
    plan.units[2] = replace(plan.units[2], echelon="squad")
    assert any("level" in p for p in plan.check())
    plan.units[2] = replace(plan.units[2], detached_reason="Detached from 3rd Platoon as the reserve")
    assert plan.check() == []


def test_the_sketch_is_one_editable_letter_page_showing_every_unit_and_phase(tmp_path):
    out = tmp_path / "sketch.pptx"
    render_coa_sketch(_plan(), str(out))
    prs = Presentation(str(out))
    assert len(prs.slides) == 1
    assert (prs.slide_width.inches, prs.slide_height.inches) == (11, 8.5)
    text = "\n".join(s.text_frame.text for s in prs.slides[0].shapes if s.has_text_frame)
    for expected in ("ME", "SE1", "SE2", "PHASE 1", "PHASE 2", "PHASE 3", "DP",
                     "NOT TO SCALE", "DRAFT"):
        assert expected in text


def test_nothing_is_drawn_off_the_page(tmp_path):
    out = tmp_path / "sketch.pptx"
    render_coa_sketch(_plan(), str(out))
    prs = Presentation(str(out))
    for s in prs.slides[0].shapes:
        assert s.left >= 0 and s.top >= 0
        assert s.left + s.width <= prs.slide_width and s.top + s.height <= prs.slide_height


def test_the_guided_menu_writes_the_sketch_or_says_why_not(tmp_path):
    from click.testing import CliRunner

    from taskorg.cli import cli

    up = tmp_path / "uploads"
    up.mkdir()
    tasks = "j. (U) Tasks to Subordinate Units.\n(U) A/9-99 IN (ME)\n1- Seize OBJ OAK\n"
    (up / "order.txt").write_text("\n".join(PAGES.values()) + tasks, encoding="utf-8")
    out = tmp_path / "out"
    args = ["start", "--uploads-dir", str(up), "--outdir", str(out)]
    result = CliRunner().invoke(cli, args, input="1\n")
    assert result.exit_code == 0, result.output
    assert (out / "threat_coa_sketch.pptx").exists()
    assert "Still to add" in result.output

    (up / "order.txt").write_text(tasks, encoding="utf-8")
    result = CliRunner().invoke(cli, args, input="1\n")
    assert result.exit_code == 0, result.output
    assert "No threat COA sketch was drawn" in result.output
    assert "earlier run" in result.output
