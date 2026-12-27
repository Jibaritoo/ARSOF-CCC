"""Command relationships and the responsibility each confers (Slice 1B).

A unit may be OPCON, TACON or ADCON to another unit, and which one
applies determines what type of responsibility the *parent* unit takes
on. These are not three interchangeable labels for "attached." Together
they delineate mission execution, tactical control, and administrative
management.

Why this module exists: rendering a bare acronym tells a company
commander what the order said but not what they are now on the hook
for. If an element is ADCON to them they own its readiness and
sustainment; if it is TACON they do not. That consequence is the part
a commander has to act on.

Source: definitions as stated by the project's subject-matter expert, a
US Army Special Forces Captains Career Course instructor with
certifying authority over junior officers' troop leading procedures.
Treated as confirmed doctrine for labeling purposes.

Deliberately absent: plain "ATTACHED". The SME defined the three
relationships below; writing a fourth definition here would merge a
guess with cited fact, which this project forbids (see CLAUDE.md,
"Confirmed vs. typical, always separate"). It renders as the bare label
until a sourced definition exists.
"""

from __future__ import annotations

from typing import Dict, Optional

_RESPONSIBILITIES: Dict[str, str] = {
    "OPCON": (
        "authority to execute missions and employ forces operationally; "
        "temporary and mission-focused"
    ),
    "TACON": (
        "authority to direct tactical movements and maneuvers; "
        "limited in scope and location"
    ),
    "ADCON": (
        "authority over administrative, logistical and support functions; "
        "receiving unit ensures readiness and sustainment"
    ),
}


def describe_command_relationship(relationship: Optional[str]) -> str:
    """Return the responsibility a command relationship confers on the
    receiving unit. Empty string when the order didn't state a
    relationship, when it's plain ATTACHED, or when it's a value with
    no sourced definition -- never a guessed gloss.
    """
    if not relationship:
        return ""
    return _RESPONSIBILITIES.get(relationship.strip().upper(), "")
