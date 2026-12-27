"""
Command-line interface.

This is intentionally a thin wrapper: every command just calls into
plain functions from `analysis/`, `generation/`, and `ingestion/`.
When this grows into an application (FastAPI service, web frontend,
etc.), that layer imports the same functions -- none of the logic
below needs to move or change.
"""

import sys
from pathlib import Path
from typing import List, Optional

import click

from opord.agents.blue_plan import addressed_companies
from opord.agents.threat_sketch import build_threat_plan
from opord.graphics.coa_plan import THREAT_STUDENT_ITEMS
from opord.graphics.coa_sketch import render_coa_sketch
from opord.orchestrator import generate_company_opord

# Windows consoles (cmd.exe, plain PowerShell 5.1) default to a legacy
# codepage (e.g. cp1252), not UTF-8 -- which crashes on the checkmark/
# warning-sign characters used below. Force UTF-8 on stdout/stderr so
# this runs the same on a default Windows terminal as anywhere else.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass  # stream doesn't support reconfigure (e.g. redirected/piped in some environments) -- best effort

from .analysis.attached import identify_attached_units
from .analysis.detached import identify_detached_units
from .analysis.graphics import validate_graphics
from .analysis.support_assets import identify_support_assets
from .analysis.validator import validate_bn_order
from .doctrine.unit_templates import DEFAULT_COMPANY_TYPE, UnknownCompanyTypeError, known_company_types
from .generation.personalize import UnknownCompanyError, generate_company_task_org_for
from .generation.pptx_generator import generate_pptx
from .generation.text_generator import render_task_org_markdown
from .ingestion.execution_matrix import load_enemy_phases
from .ingestion.extractor import extract_bn_order
from .ingestion.loader import (
    SUPPORTED_SUFFIXES,
    UnreadableOrderError,
    load_order_pages,
    load_order_text,
)
from .models import BNOrder


def _run_all_validations(order: BNOrder):
    flags = []
    flags += validate_bn_order(order)
    flags += identify_attached_units(order)
    flags += identify_detached_units(order)
    flags += identify_support_assets(order)
    flags += validate_graphics(order)
    return flags


def _echo_flags(flags) -> None:
    if not flags:
        click.echo("✅ No validation flags. BN order looks complete.")
        return
    click.echo(f"⚠️  {len(flags)} validation flag(s):")
    for f in flags:
        click.echo(f"  [Slice {f.slice_id}] {f.field}: {f.message} ({f.severity})")


def _resolve_company(order: BNOrder, company_name, company_type):
    """Slice 1K (consulting Slice 1G's doctrine templates): prompt
    interactively if --company wasn't given, then build the scoped
    task org (including doctrinal subordinate structure per
    --company-type). Exits with a clear message if the requested
    company or company type isn't recognized.
    """
    if not company_name:
        known = ", ".join(u.name for u in order.organic_units) or "(none found)"
        click.echo(f"Organic companies in this BN order: {known}")
        company_name = click.prompt("Which company are you")

    try:
        return generate_company_task_org_for(order, company_name, company_type=company_type)
    except UnknownCompanyError as e:
        raise click.ClickException(str(e))
    except UnknownCompanyTypeError as e:
        raise click.ClickException(str(e))


_company_type_option = click.option(
    "--company-type",
    "company_type",
    default=DEFAULT_COMPANY_TYPE,
    show_default=True,
    type=click.Choice(known_company_types()),
    help="Doctrine template for subordinate structure (Slice 1G).",
)


@click.group()
def cli():
    """BN Order -> Company Task Organization generator."""


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.option("--out", "out_path", default="order.json", help="Where to write extracted BN order JSON.")
def ingest(input_path, out_path):
    """Slices 1A/1E: Read and dissect a BN order (text)."""
    raw_text = load_order_text(input_path)
    order = extract_bn_order(raw_text)
    Path(out_path).write_text(order.model_dump_json(indent=2), encoding="utf-8")
    click.echo(f"Extracted BN order -> {out_path}")


@cli.command()
@click.argument("order_path", type=click.Path(exists=True))
def validate(order_path):
    """Slices 1A/1B/1C/1D/1E: Validate BN order completeness and flag gaps."""
    order = BNOrder.model_validate_json(Path(order_path).read_text())
    _echo_flags(_run_all_validations(order))


@cli.command("generate-text")
@click.argument("order_path", type=click.Path(exists=True))
@click.option("--company", "company_name", default=None, help="Company designation, e.g. 'A/1-23 IN'. Prompted if omitted.")
@_company_type_option
@click.option("--out", "out_path", default="company_taskorg.md")
def generate_text(order_path, company_name, company_type, out_path):
    """Slices 1G/1I/1K: Generate this company's task organization in text."""
    order = BNOrder.model_validate_json(Path(order_path).read_text())
    task_org = _resolve_company(order, company_name, company_type)
    Path(out_path).write_text(render_task_org_markdown(task_org), encoding="utf-8")
    click.echo(f"Company task org written -> {out_path}")


@cli.command("generate-pptx")
@click.argument("order_path", type=click.Path(exists=True))
@click.option("--company", "company_name", default=None, help="Company designation, e.g. 'A/1-23 IN'. Prompted if omitted.")
@_company_type_option
@click.option("--out", "out_path", default="company_taskorg.pptx")
def generate_pptx_cmd(order_path, company_name, company_type, out_path):
    """Slices 1G/1J/1K: Generate this company's task organization as a PowerPoint graphic."""
    order = BNOrder.model_validate_json(Path(order_path).read_text())
    task_org = _resolve_company(order, company_name, company_type)
    generate_pptx(task_org, out_path)
    click.echo(f"Company task org slide written -> {out_path}")


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.option("--company", "company_name", default=None, help="Company designation, e.g. 'A/1-23 IN'. Prompted if omitted.")
@_company_type_option
@click.option("--outdir", default=".", help="Output directory for generated files.")
def run(input_path, company_name, company_type, outdir):
    """Full pipeline end-to-end: ingest -> validate -> prompt for your company -> generate text + pptx."""
    raw_text = load_order_text(input_path)
    order = extract_bn_order(raw_text)

    flags = _run_all_validations(order)
    order.validation_flags = flags
    _echo_flags(flags)

    task_org = _resolve_company(order, company_name, company_type)

    if task_org.warnings:
        click.echo(f"⚠️  {len(task_org.warnings)} attribution warning(s):")
        for w in task_org.warnings:
            click.echo(f"  {w}")

    outdir_path = Path(outdir)
    outdir_path.mkdir(parents=True, exist_ok=True)

    md_path = outdir_path / "company_taskorg.md"
    md_path.write_text(render_task_org_markdown(task_org), encoding="utf-8")
    click.echo(f"Text task org -> {md_path}")

    pptx_path = outdir_path / "company_taskorg.pptx"
    generate_pptx(task_org, str(pptx_path))
    click.echo(f"PPTX task org -> {pptx_path}")


def _default_uploads_dir() -> Path:
    return Path(__file__).resolve().parent.parent / "data" / "uploads"


def _choose(label: str, options: List[str], default_index: Optional[int] = None) -> str:
    """Numbered menu. Selection is by index so a designation can't be
    mistyped -- the reason this exists instead of a free-text prompt.
    """
    for i, opt in enumerate(options, 1):
        click.echo(f"  [{i}] {opt}" + ("  (default)" if default_index == i else ""))
    idx = click.prompt(label, type=click.IntRange(1, len(options)), default=default_index)
    return options[idx - 1]


def _unsupported_files_error(found: List[Path]) -> click.ClickException:
    """Slice 1L: an unreadable upload is refused by name, never
    silently skipped."""
    names = ", ".join(f.name for f in found)
    return click.ClickException(
        f"No usable order file. Found: {names}\n\n"
        f"Supported formats: {', '.join(SUPPORTED_SUFFIXES)}."
    )


def _select_order_file(uploads_dir: Path) -> Path:
    uploads_dir.mkdir(parents=True, exist_ok=True)
    click.echo(f"Upload your OPORD file here: {uploads_dir}")

    def scan():
        files = sorted(p for p in uploads_dir.iterdir() if p.is_file())
        return [p for p in files if p.suffix.lower() in SUPPORTED_SUFFIXES], files

    usable, found = scan()
    if not found:
        click.echo("That folder is empty right now.")
        click.prompt(
            "Drop your order in, then press Enter to continue",
            default="",
            show_default=False,
            prompt_suffix="",
        )
        usable, found = scan()

    if not found:
        raise click.ClickException(
            f"Still nothing in {uploads_dir}. Add a plain-text order file and run this again."
        )
    if not usable:
        raise _unsupported_files_error(found)

    if len(usable) == 1:
        click.echo(f"Using: {usable[0].name}")
        return usable[0]

    click.echo("\nWhich order do you want to use?")
    return uploads_dir / _choose("Order file", [p.name for p in usable])


_NO_TASK_ORG = "None of these - leave the task organization blank"


def _no_companies_error(order_file: Path) -> click.ClickException:
    return click.ClickException(
        f"{order_file.name} was read successfully, but no organic companies were found "
        "in it.\n\n"
        "A real OPORD usually states its task organization in Annex A as an org chart, "
        "which this tool cannot turn into units reliably yet (see specs/SLICE_1M.md). It "
        "also found no companies under Tasks to Subordinate Units.\n\n"
        "For now: transcribe the task organization into a .txt file and put it in the same "
        "folder. data/tomahawk_strike_bn_order.txt shows the expected format."
    )


def _find_task_org(order_file: Path, pages) -> Optional[BNOrder]:
    """The battalion task organization, from the order itself or from a
    transcription beside it. None when the user goes on without one."""
    order = extract_bn_order("\n".join(pages[n] for n in sorted(pages)))
    if order.organic_units:
        return order

    click.echo(f"\n{order_file.name} has no task organization this tool can read. "
               "It is probably an org chart in Annex A.")
    candidates = {}
    for p in sorted(order_file.parent.iterdir()):
        if p == order_file or not p.is_file() or p.suffix.lower() not in SUPPORTED_SUFFIXES:
            continue
        try:
            other = extract_bn_order(load_order_text(str(p)))
        except (UnreadableOrderError, UnicodeDecodeError):
            click.echo(f"  Could not read {p.name}, so it is not offered below.")
            continue
        if other.organic_units:
            candidates[p.name] = other
    if not candidates:
        return None

    click.echo("Use the task organization from one of these files?")
    return candidates.get(_choose("Task organization", [*candidates, _NO_TASK_ORG]))


@cli.command()
@click.option(
    "--uploads-dir",
    "uploads_dir",
    default=None,
    type=click.Path(path_type=Path),
    help="Folder to read OPORD files from. Defaults to data/uploads/.",
)
@click.option("--outdir", default="out", show_default=True, help="Output directory for generated files.")
def start(uploads_dir, outdir):
    """Slice 1L: Guided walkthrough -- pick an order, pick your company, get the full draft order."""
    order_file = _select_order_file(uploads_dir or _default_uploads_dir())

    try:
        pages = load_order_pages(str(order_file))
    except UnreadableOrderError as e:
        raise click.ClickException(str(e))

    line_count = sum(len(t.splitlines()) for t in pages.values())
    click.echo(f"Read {line_count} lines of text from {order_file.name}.")

    bn_order = _find_task_org(order_file, pages)
    companies = [u.name for u in bn_order.organic_units] if bn_order else addressed_companies(pages)
    if not companies:
        raise _no_companies_error(order_file)

    click.echo("\nCompanies found in this order:")
    company_name = _choose("What company are you", companies)

    task_org = None
    if bn_order:
        flags = _run_all_validations(bn_order)
        bn_order.validation_flags = flags

        click.echo("\nWhich doctrine template fits your company?")
        types = known_company_types()
        company_type = _choose(
            "Company type",
            types,
            default_index=types.index(DEFAULT_COMPANY_TYPE) + 1,
        )
        task_org = _resolve_company(bn_order, company_name, company_type)

        click.echo("")
        _echo_flags(flags)
        if task_org.warnings:
            click.echo(f"⚠️  {len(task_org.warnings)} attribution warning(s):")
            for w in task_org.warnings:
                click.echo(f"  {w}")

    result = generate_company_opord(pages, company_name, task_org)

    outdir_path = Path(outdir)
    outdir_path.mkdir(parents=True, exist_ok=True)
    written = []
    for name, text in (
        ("company_opord.md", result.markdown),
        ("company_warno.md", result.warno_markdown),
        ("rubric_check.md", result.rubric_markdown),
    ):
        (outdir_path / name).write_text(text, encoding="utf-8")
        written.append(name)

    sketch_name = "threat_coa_sketch.pptx"
    plan = build_threat_plan(pages, load_enemy_phases(str(order_file)))
    problems = plan.check() if plan else ["The order has no enemy course of action this tool can read."]
    if not problems:
        render_coa_sketch(plan, str(outdir_path / sketch_name))
        written.append(sketch_name)

    task_org_files = ("company_taskorg.md", "company_taskorg.pptx")
    if task_org:
        (outdir_path / task_org_files[0]).write_text(
            render_task_org_markdown(task_org), encoding="utf-8")
        generate_pptx(task_org, str(outdir_path / task_org_files[1]))
        written.extend(task_org_files)
    else:
        click.echo("\n⚠️  The task organization is blank in this draft. You have to fill it in.")
        stale = [n for n in task_org_files if (outdir_path / n).exists()]
        if stale:
            click.echo(f"  {', '.join(stale)} in the output folder came from an earlier run. "
                       "Do not brief from them.")

    click.echo(f"\nDone. Files written to {outdir_path.resolve()}")
    for name in written:
        click.echo(f"  {name}")

    if problems:
        click.echo("\nNo threat COA sketch was drawn:")
        for p in problems:
            click.echo(f"  {p}")
        if (outdir_path / sketch_name).exists():
            click.echo(f"  {sketch_name} in the output folder came from an earlier run.")
    else:
        click.echo("\nThe threat COA sketch is a starting draft, so it still counts as a graphic to make.")
        for n in plan.notes:
            click.echo(f"  Check: {n}")
        click.echo(f"  Still to add: {'; '.join(THREAT_STUDENT_ITEMS)}")

    report = result.rubric
    total = len(report.present) + len(report.pending) + len(report.missing)
    click.echo(f"\nRubric check: {len(report.present)} of {total} blocks have content. "
               "That means present, not graded.")
    for b in report.pending:
        click.echo(f"  Needs your input: {b.title}")
    for b in report.missing:
        click.echo(f"  Missing: {b.title}")
    if report.missing_graphics:
        click.echo(f"  Graphics you still have to make: {', '.join(report.missing_graphics)}")


if __name__ == "__main__":
    cli()
