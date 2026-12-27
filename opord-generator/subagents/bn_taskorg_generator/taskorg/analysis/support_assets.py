"""Slice 1D -- Identify Support Assets (Direct + General Support).

Acceptance criteria: BN order is read; general and direct support
assets are identified; missing information is flagged independently
for each (an order can have one without the other).
"""

from typing import List

from ..models import BNOrder, ValidationFlag


def identify_support_assets(order: BNOrder) -> List[ValidationFlag]:
    flags: List[ValidationFlag] = []

    if not order.direct_support_assets:
        flags.append(
            ValidationFlag(
                slice_id="1D",
                field="direct_support_assets",
                message=(
                    "No direct support assets found. Confirm the BN order "
                    "genuinely has none, or that extraction missed them."
                ),
                severity="warning",
            )
        )

    if not order.general_support_assets:
        flags.append(
            ValidationFlag(
                slice_id="1D",
                field="general_support_assets",
                message=(
                    "No general support assets found. Confirm the BN order "
                    "genuinely has none, or that extraction missed them."
                ),
                severity="warning",
            )
        )

    return flags
