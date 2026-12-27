"""Slice 1A -- Receive BN Order (Text).

Acceptance criteria: BN order is read; missing information is
identified; ensure BN task org line (organic) is present.
"""

from typing import List

from ..models import BNOrder, ValidationFlag


def validate_bn_order(order: BNOrder) -> List[ValidationFlag]:
    flags: List[ValidationFlag] = []

    if not order.task_org_line_present:
        flags.append(
            ValidationFlag(
                slice_id="1A",
                field="task_org_line",
                message="No task organization line found in BN order.",
                severity="missing",
            )
        )

    if not order.organic_units:
        flags.append(
            ValidationFlag(
                slice_id="1A",
                field="organic_units",
                message="No organic units identified in BN order.",
                severity="missing",
            )
        )

    return flags
