"""Slice 1B -- Identify Attached Units.

Acceptance criteria: BN order is read; attached units are identified;
missing attached information is flagged.
"""

from typing import List

from ..models import BNOrder, ValidationFlag


def identify_attached_units(order: BNOrder) -> List[ValidationFlag]:
    flags: List[ValidationFlag] = []

    if not order.attached_units:
        flags.append(
            ValidationFlag(
                slice_id="1B",
                field="attached_units",
                message=(
                    "No attached units found. Confirm the BN order genuinely "
                    "has no attachments, or that extraction missed them."
                ),
                severity="warning",
            )
        )

    return flags
