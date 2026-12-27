"""Slice 1E -- Receive BN Order (Graphics).

Acceptance criteria: BN graphics are read; missing or incomplete
graphic information is flagged.
"""

from typing import List

from ..models import BNOrder, ValidationFlag


def validate_graphics(order: BNOrder) -> List[ValidationFlag]:
    flags: List[ValidationFlag] = []

    if not order.control_measures:
        flags.append(
            ValidationFlag(
                slice_id="1E",
                field="control_measures",
                message=(
                    "No graphic control measures detected (phase lines, "
                    "boundaries, objectives, checkpoints, axis of advance)."
                ),
                severity="missing",
            )
        )

    return flags
