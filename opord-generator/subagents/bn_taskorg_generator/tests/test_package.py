"""Slice 9 test targets. The order text is fictional."""

import io
import threading
import urllib.request
import zipfile

from docx import Document
from pptx import Presentation

from opord.agents.friendly_plan import build_friendly_plan
from opord.package import GRAPHIC_FILES, build_package
from opord.web import make_server

ORDER = """1.(U) Situation.
a.(U) Area of Interest. OBJ OAK (17S PU 4369 3074), OBJ ELM (17S PU 4290 3109).
Obstacles: Concrete walls around the granary.
(4) Enemy Most Probable Course of Action.
(U) The purpose of the ENY's operation is to maintain control of the valley. The ENY will
accomplish this by conducting an area defense anchored around strong points IVO of the Radio
tower and the Granary. The ENY's decisive point is the retention of the town center. This
is decisive because it prevents coalition forces from reinstating the council. One
Rebel platoon (+), the ME, retains the radio tower and granary IOT maintain control of
the valley. A second platoon, SE1, retains IVO the Rail Yards IOT protect ME's
southwestern flank.
d. (U) Friendly Forces.
2. (U) Mission. TF 9-99 IN attacks to seize the town center NLT 250000RJUN2027 IOT restore the council.
3. (U) Execution.
j. (U) Tasks to Subordinate Units.
(U) A/9-99 IN (S) (ME)
1- 2nd in Order of Movement behind BN Scouts
2- Seize OBJ OAK
3- Establish blocking positions
4. (U) Sustainment.
(U) Class I at the company trains.
5. (U) Command and Signal.
(U) Command Group at ATK JETS.
"""


def _order_file(tmp_path, text=ORDER):
    path = tmp_path / "order.txt"
    path.write_text(text, encoding="utf-8")
    return path


def test_friendly_plan_follows_the_sketch_rules_and_says_it_is_a_proposal():
    plan = build_friendly_plan({1: ORDER}, "A/9-99")

    assert plan.check() == []
    assert plan.side == "friendly" and plan.decisive_phase == 3
    assert [u.role for u in plan.units] == ["ME", "SE1", "SE2"]
    assert plan.units[0].task == "seize" and plan.units[0].sites == ["OBJ OAK"]
    assert any("proposed" in n.lower() for n in plan.notes)


def test_no_friendly_plan_without_a_tactical_task():
    assert build_friendly_plan({1: ORDER}, "Z/1-11") is None


def test_the_package_holds_every_graphic_and_a_word_order(tmp_path):
    result = build_package(_order_file(tmp_path), "A/9-99", tmp_path / "out")

    assert result.skipped == {}
    for name in GRAPHIC_FILES.values():
        assert len(Presentation(str(tmp_path / "out" / name)).slides) >= 1
    text = "\n".join(p.text for p in Document(str(tmp_path / "out" / "company_opord.docx")).paragraphs)
    assert "Seize OBJ OAK" in text


def test_a_missing_enemy_coa_skips_the_threat_products_and_says_why(tmp_path):
    text = ORDER.replace("Enemy Most Probable Course of Action", "Enemy notes")

    result = build_package(_order_file(tmp_path, text), "A/9-99", tmp_path / "out")

    assert set(result.skipped) == {"ENY COA SKETCH", "ENY SITTEMP"}
    assert not (tmp_path / "out" / GRAPHIC_FILES["ENY SITTEMP"]).exists()


def test_the_web_page_turns_an_upload_into_a_zip():
    server = make_server(0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_address[1]}/build"
    mark = "XYZ"
    body = (f"--{mark}\r\nContent-Disposition: form-data; name=\"company\"\r\n\r\nA/9-99\r\n"
            f"--{mark}\r\nContent-Disposition: form-data; name=\"order\"; filename=\"o.txt\"\r\n"
            f"Content-Type: text/plain\r\n\r\n{ORDER}\r\n--{mark}--\r\n").encode()
    request = urllib.request.Request(
        url, body, {"Content-Type": f"multipart/form-data; boundary={mark}"})
    try:
        with urllib.request.urlopen(request) as response:
            names = zipfile.ZipFile(io.BytesIO(response.read())).namelist()
    finally:
        server.shutdown()
        server.server_close()

    assert "company_opord.docx" in names
    assert set(GRAPHIC_FILES.values()) <= set(names)
