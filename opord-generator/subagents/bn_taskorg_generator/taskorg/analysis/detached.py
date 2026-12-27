"""Slice 1C -- Identify Detached Units.

Acceptance criteria: BN order is read; detached units are identified;
missing detached information is flagged.
"""

from typing import List

from ..models import BNOrder, ValidationFlag


def identify_detached_units(order: BNOrder) -> List[ValidationFlag]:
    flags: List[ValidationFlag] = []

    if not order.detached_units:
        flags.append(
            ValidationFlag(
                slice_id="1C",
                field="detached_units",
                message=(
                    "No detached units found. Confirm the BN order genuinely "
                    "has no detachments, or that extraction missed them."
                ),
                severity="warning",
            )
        )

    return flags
