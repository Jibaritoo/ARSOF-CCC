"""Read what the enemy does in each phase from the order's execution matrix.

The matrix is a ruled table, so its cells come from the table lines.
Flat text interleaves the columns and cannot be split back apart.
"""

from pathlib import Path
from typing import List, Optional, Sequence, Tuple


def _clean(cell: Optional[str]) -> str:
    # "Counter-\nRecon" is one hyphenated word broken across lines.
    return " ".join((cell or "").replace("-\n", "-").split())


def enemy_row(table: Sequence[Sequence[Optional[str]]]) -> Optional[List[str]]:
    """The Enemy row's four phase cells, or None if this is not the matrix."""
    if not any(sum("phase" in (c or "").lower() for c in row) == 4 for row in table):
        return None
    for row in table:
        cells = [_clean(c) for c in row]
        if cells and cells[0].lower() == "enemy" and len(cells) == 5:
            return cells[1:]
    return None


def load_enemy_phases(path: str) -> Optional[Tuple[List[str], int]]:
    """(four phase actions, page number) from a PDF order, or None."""
    if Path(path).suffix.lower() != ".pdf":
        return None
    import pdfplumber

    with pdfplumber.open(path) as pdf:
        for number, page in enumerate(pdf.pages, 1):
            if "phase" not in (page.extract_text() or "").lower():
                continue
            for table in page.extract_tables():
                row = enemy_row(table)
                if row:
                    return row, number
    return None
