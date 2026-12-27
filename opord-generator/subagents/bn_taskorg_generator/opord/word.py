"""Slice 9 -- the assembled order as a Word document. Assembly only."""

from docx import Document

from .assembly import assemble_markdown


def write_docx(order, out_path: str) -> str:
    doc = Document()
    for line in assemble_markdown(order).splitlines():
        line = "".join(ch for ch in line if ch == "\t" or ch >= " ")
        if not line.strip():
            continue
        head = len(line) - len(line.lstrip("#"))
        if head and line[head:head + 1] == " ":
            doc.add_heading(line[head + 1:], level=head - 1)
        elif line.startswith("- [ ] "):
            doc.add_paragraph("\u2610 " + line[6:])
        elif line.startswith("- "):
            doc.add_paragraph(line[2:], style="List Bullet")
        else:
            doc.add_paragraph(line.lstrip("> ").replace("**", "").strip("*"))
    doc.save(out_path)
    return out_path
