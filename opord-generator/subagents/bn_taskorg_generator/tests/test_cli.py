"""CLI-level tests for Slice 1K's interactive prompt behavior and
Slice 1L's guided intake flow."""

from pathlib import Path

from click.testing import CliRunner

from taskorg.cli import cli

TWO_COMPANY_ORDER = """\
1. TASK ORGANIZATION

Organic: A/4-23, B/4-23

Attached:
- 12 EN Squad 1/A: ATT to A/4-23, standing relationship

Direct Support:
- A/3-19 FA (M119 105mm Howitzer): DS to 4-23, for duration of operation

3. EXECUTION
Control measures: PL PERSHING.
"""

SAMPLE_ORDER = """\
1. TASK ORGANIZATION

Organic: A/1-23 IN, B/1-23 IN

Attached:
- 1st Platoon, D/1-23 AR: ATT to A/1-23 IN, NLT 220600ZAUG26

3. EXECUTION
Control measures: PL AMBER.
"""


def test_generate_text_prompts_when_company_omitted(tmp_path):
    order_file = tmp_path / "order.txt"
    order_file.write_text(SAMPLE_ORDER)

    runner = CliRunner()

    ingest_result = runner.invoke(cli, ["ingest", str(order_file), "--out", str(tmp_path / "order.json")])
    assert ingest_result.exit_code == 0

    result = runner.invoke(
        cli,
        ["generate-text", str(tmp_path / "order.json"), "--out", str(tmp_path / "taskorg.md")],
        input="A/1-23 IN\n",
    )

    assert result.exit_code == 0
    assert "Which company are you" in result.output
    assert (tmp_path / "taskorg.md").exists()
    content = (tmp_path / "taskorg.md").read_text()
    assert "A/1-23 IN" in content
    assert "1st Platoon, D/1-23 AR" in content


def test_generate_text_unknown_company_gives_clear_error(tmp_path):
    order_file = tmp_path / "order.txt"
    order_file.write_text(SAMPLE_ORDER)

    runner = CliRunner()
    runner.invoke(cli, ["ingest", str(order_file), "--out", str(tmp_path / "order.json")])

    result = runner.invoke(
        cli,
        ["generate-text", str(tmp_path / "order.json"), "--company", "Z/9-99 IN", "--out", str(tmp_path / "taskorg.md")],
    )

    assert result.exit_code != 0
    assert "A/1-23 IN" in result.output  # known companies listed in the error


# --- Slice 1L: guided intake -------------------------------------------------


def _uploads(tmp_path, name="tomahawk.txt", content=TWO_COMPANY_ORDER):
    up = tmp_path / "uploads"
    up.mkdir(exist_ok=True)
    if name:
        (up / name).write_text(content, encoding="utf-8")
    return up


def test_start_reports_the_upload_folder_path(tmp_path):
    """'Where do I put the file' must have one copyable answer."""
    up = _uploads(tmp_path)
    result = CliRunner().invoke(
        cli,
        ["start", "--uploads-dir", str(up), "--outdir", str(tmp_path / "out")],
        input="1\n1\n",
    )
    assert str(up) in result.output


def test_start_auto_selects_a_lone_order_file(tmp_path):
    up = _uploads(tmp_path)
    result = CliRunner().invoke(
        cli,
        ["start", "--uploads-dir", str(up), "--outdir", str(tmp_path / "out")],
        input="1\n1\n",
    )
    assert result.exit_code == 0
    assert "tomahawk.txt" in result.output


def test_start_offers_companies_derived_from_the_uploaded_order(tmp_path):
    """The menu must come from parsing the order, not from the user."""
    up = _uploads(tmp_path)
    result = CliRunner().invoke(
        cli,
        ["start", "--uploads-dir", str(up), "--outdir", str(tmp_path / "out")],
        input="1\n1\n",
    )
    assert "A/4-23" in result.output
    assert "B/4-23" in result.output


def test_start_selects_company_by_number_not_typed_name(tmp_path):
    """Picking option 2 must yield the SECOND company, proving the
    choice is by index -- the whole point of a menu is that a
    designation can't be mistyped."""
    up = _uploads(tmp_path)
    out = tmp_path / "out"
    result = CliRunner().invoke(
        cli,
        ["start", "--uploads-dir", str(up), "--outdir", str(out)],
        input="2\n1\n",
    )
    assert result.exit_code == 0
    content = (out / "company_taskorg.md").read_text(encoding="utf-8")
    assert "B/4-23" in content


def test_start_writes_output_files_to_the_reported_directory(tmp_path):
    up = _uploads(tmp_path)
    out = tmp_path / "out"
    result = CliRunner().invoke(
        cli,
        ["start", "--uploads-dir", str(up), "--outdir", str(out)],
        input="1\n1\n",
    )
    assert result.exit_code == 0
    assert (out / "company_taskorg.md").exists()
    assert str(out) in result.output


def test_start_surfaces_slice_1k_attribution_warnings(tmp_path):
    """The battalion-attributed FA battery must be reported here too --
    the guided flow can't be a place where the silent-drop fix gets
    lost."""
    up = _uploads(tmp_path)
    result = CliRunner().invoke(
        cli,
        ["start", "--uploads-dir", str(up), "--outdir", str(tmp_path / "out")],
        input="1\n1\n",
    )
    assert "A/3-19 FA" in result.output


def test_start_accepts_a_pdf_order(tmp_path):
    """Real orders arrive as PDF -- the guided flow has to take one."""
    import shutil

    up = tmp_path / "uploads"
    up.mkdir()
    shutil.copy(Path(__file__).parent / "fixtures" / "text_order.pdf", up / "order.pdf")

    result = CliRunner().invoke(
        cli,
        ["start", "--uploads-dir", str(up), "--outdir", str(tmp_path / "out")],
        input="1\n1\n",
    )
    assert result.exit_code == 0, result.output
    assert "order.pdf" in result.output
    assert "A/1-23 IN" in result.output


def test_start_rejects_an_unsupported_format_by_name(tmp_path):
    up = tmp_path / "uploads"
    up.mkdir()
    (up / "order.docx").write_bytes(b"not a docx")

    result = CliRunner().invoke(
        cli, ["start", "--uploads-dir", str(up), "--outdir", str(tmp_path / "out")]
    )
    assert result.exit_code != 0
    assert "order.docx" in result.output


def test_start_explains_when_a_readable_order_has_no_parseable_task_org(tmp_path):
    """The realistic PDF outcome: text reads fine, but the task org is
    an org chart the extractor can't parse. That must be explained, not
    reported as an empty task org."""
    up = _uploads(tmp_path, name="prose.txt", content="1. SITUATION\nEnemy forces are present.\n")

    result = CliRunner().invoke(
        cli, ["start", "--uploads-dir", str(up), "--outdir", str(tmp_path / "out")]
    )
    assert result.exit_code != 0
    lowered = result.output.lower()
    assert "org chart" in lowered or "annex a" in lowered


def test_start_on_empty_folder_shows_path_and_does_not_traceback(tmp_path):
    up = tmp_path / "uploads"
    up.mkdir()
    result = CliRunner().invoke(
        cli, ["start", "--uploads-dir", str(up), "--outdir", str(tmp_path / "out")], input="\n"
    )
    assert result.exception is None or isinstance(result.exception, SystemExit)
    assert str(up) in result.output


def test_start_with_no_companies_says_so_instead_of_empty_menu(tmp_path):
    up = _uploads(tmp_path, name="bare.txt", content="3. EXECUTION\nNothing useful here.\n")
    result = CliRunner().invoke(
        cli, ["start", "--uploads-dir", str(up), "--outdir", str(tmp_path / "out")]
    )
    assert result.exit_code != 0
    assert "no organic companies" in result.output.lower()


# --- Slice 1L: the full order from the menu ----------------------------------

ORDER_WITHOUT_TASK_ORG = """\
1.(U) Situation.
(U)Task Organization: Refer to Annex A (Task Organization).
2. (U) Mission. TF 4-23 IN (S) attacks to seize key infrastructure.
3. (U) Execution.
j. (U) Tasks to Subordinate Units.
(U) A/4-23 IN (S) (ME)
1- Seize OBJ BEARS
(U) B/4-23 IN (S) (SE1)
1- Seize OBJ COLTS
4. (U) Sustainment.
Companies draw supplies at ATK JETS.
"""


def _start(up, out, keys):
    return CliRunner().invoke(
        cli, ["start", "--uploads-dir", str(up), "--outdir", str(out)], input=keys
    )


def test_start_writes_the_order_the_warno_and_the_rubric_check(tmp_path):
    out = tmp_path / "out"
    result = _start(_uploads(tmp_path), out, "1\n1\n")

    assert result.exit_code == 0, result.output
    for name, marker in (("company_opord.md", "OPERATION ORDER - A/4-23"),
                         ("company_warno.md", "WARNING ORDER - A/4-23"),
                         ("rubric_check.md", "Rubric Compliance")):
        assert marker in (out / name).read_text(encoding="utf-8")
        assert name in result.output


def test_start_uses_a_task_org_from_a_second_file(tmp_path):
    up = _uploads(tmp_path, name="a_order.txt", content=ORDER_WITHOUT_TASK_ORG)
    _uploads(tmp_path, name="b_taskorg.txt")
    out = tmp_path / "out"
    # order 1, task org file 1, company 2 (B), default template
    result = _start(up, out, "1\n1\n2\n1\n")

    assert result.exit_code == 0, result.output
    text = (out / "company_opord.md").read_text(encoding="utf-8")
    assert "OBJ COLTS" in text
    assert "Organic Structure" in text
    assert (out / "company_taskorg.md").exists()


def test_start_can_skip_the_task_org_and_says_what_is_missing(tmp_path):
    up = _uploads(tmp_path, name="a_order.txt", content=ORDER_WITHOUT_TASK_ORG)
    _uploads(tmp_path, name="b_taskorg.txt")
    out = tmp_path / "out"
    # order 1, skip (option 2), company 1
    result = _start(up, out, "1\n2\n1\n")

    assert result.exit_code == 0, result.output
    assert "OBJ BEARS" in (out / "company_opord.md").read_text(encoding="utf-8")
    assert not (out / "company_taskorg.md").exists()
    assert "task organization is blank" in result.output.lower()


def test_start_calls_out_task_org_files_left_by_an_earlier_run(tmp_path):
    up = _uploads(tmp_path, name="a_order.txt", content=ORDER_WITHOUT_TASK_ORG)
    out = tmp_path / "out"
    out.mkdir()
    (out / "company_taskorg.md").write_text("old")
    result = _start(up, out, "1\n")

    assert result.exit_code == 0, result.output
    assert "earlier run" in result.output.lower()


def test_pdf_pages_stay_separate_for_citations():
    from taskorg.ingestion.loader import load_order_pages, load_order_text

    pdf = str(Path(__file__).parent / "fixtures" / "text_order.pdf")
    pages = load_order_pages(pdf)
    assert min(pages) == 1
    assert "\n".join(pages[n] for n in sorted(pages)) == load_order_text(pdf)


def test_only_companies_are_offered_from_the_task_headings():
    from opord.agents.blue_plan import addressed_companies

    pages = {1: ORDER_WITHOUT_TASK_ORG.replace(
        "4. (U) Sustainment.",
        "(U) 2/C/1-23 (Reserves)\n(U) BN Scouts (Sustaining Effort)\n"
        "(U) HHC (Sustaining Effort)\n4. (U) Sustainment.")}
    assert addressed_companies(pages) == ["A/4-23", "B/4-23", "HHC"]
