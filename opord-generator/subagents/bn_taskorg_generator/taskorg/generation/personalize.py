"""Slice 1K -- Assemble Personalized Task Organization for Requesting Unit.

Acceptance criteria: requesting company X gets a task org containing
X itself plus only the attached/detached/direct-support/general-
support elements specifically attributed to X in the BN order, plus
its doctrinal subordinate structure (Slice 1G). Unattributed elements
are surfaced as a warning, never silently dropped or silently
included. An unknown company raises a clear, catchable error.
Elements detached FROM X are labeled explicitly as leaving X's
command, and cross-referenced against X's doctrinal structure where a
name match is found, not just listed separately.
"""

from __future__ import annotations

from typing import List, Optional

from ..doctrine.common_capabilities import suggest_typical_capabilities
from ..doctrine.unit_templates import DEFAULT_COMPANY_TYPE, get_subordinate_structure
from ..models import BNOrder, CompanyTaskOrg, Unit


class UnknownCompanyError(ValueError):
    """Raised when the requested company isn't an organic unit in the BN order."""

    def __init__(self, company_name: str, known: List[str]):
        self.company_name = company_name
        self.known = known
        known_str = ", ".join(known) if known else "(no organic units found in BN order)"
        super().__init__(
            f"'{company_name}' not found among organic BN units. Known organic units: {known_str}"
        )


def _find_organic_company(order: BNOrder, company_name: str) -> Unit:
    target = company_name.strip().lower()
    for unit in order.organic_units:
        if unit.name.strip().lower() == target:
            return unit
    raise UnknownCompanyError(company_name, known=[u.name for u in order.organic_units])


def _scope_to_company(units: List[Unit], company_name: str) -> List[Unit]:
    target = company_name.strip().lower()
    return [u for u in units if u.parent_unit and u.parent_unit.strip().lower() == target]


def _with_typical_capabilities(units: List[Unit]) -> List[Unit]:
    """Slice 1H: annotate each unit with 'common knowledge' typical
    capabilities, WITHOUT mutating the original Unit objects (which
    belong to the shared BNOrder and may be reused across multiple
    calls, e.g. generating task orgs for several companies from the
    same order). Returns fresh copies.
    """
    return [
        u.model_copy(update={"typical_capabilities": suggest_typical_capabilities(u.name)})
        for u in units
    ]


def _unscopable(units: List[Unit], organic_units: List[Unit]) -> tuple:
    """Split elements that reach NO company's task org into the two
    reasons they can fail to scope. Both must warn.

    A non-empty parent_unit is not evidence an element was scoped:
    support assets are routinely attributed to the battalion itself
    ("A/3-19 FA ... DS to 4-23"), which matches no company name in
    _scope_to_company() and previously slipped past a bare
    `not u.parent_unit` check -- so it vanished from every company's
    output silently. Keeping the two cases distinct lets the warning
    tell a commander which parent an element actually claimed.

    Returns (unattributed, misattributed).
    """
    known = {u.name.strip().lower() for u in organic_units}
    unattributed = [u for u in units if not u.parent_unit]
    misattributed = [
        u for u in units if u.parent_unit and u.parent_unit.strip().lower() not in known
    ]
    return unattributed, misattributed


def _mark_detachments_in_structure(subordinate_structure: List[Unit], detached: List[Unit]) -> List[str]:
    """Slice 1G: cross-reference detached elements against the
    doctrinal squad-level structure by name. Heuristic (substring,
    case-insensitive) -- BN order naming won't always match doctrinal
    template naming exactly, so this catches obvious cases and is
    explicitly not guaranteed complete.

    Known ambiguity: squad names repeat across platoons (every
    platoon has a "Weapons Squad"), and a BN order typically won't
    specify which platoon's weapons squad was detached. When a name
    matches more than one candidate squad, ALL matching candidates are
    flagged rather than guessing which one -- consistent with this
    project's flag-don't-guess rule. A human has to confirm which
    platoon it actually was.
    """
    matched: List[str] = []
    for platoon in subordinate_structure:
        for squad in platoon.subordinates:
            for d in detached:
                if d.name.strip().lower() in squad.name.strip().lower() or squad.name.strip().lower() in d.name.strip().lower():
                    squad.notes = f"DETACHED per BN order -- see {d.name}"
                    matched.append(squad.name)
    return matched


def _is_headquarters_company(company_name: str) -> bool:
    """An HHC (Headquarters and Headquarters Company) has a
    fundamentally different internal structure than a line rifle
    company (staff/support platoons, not rifle platoons). Detected by
    "HHC" appearing in the company designation, so it can be routed to
    the correct doctrine template automatically (Slice 1G).
    """
    return "hhc" in company_name.strip().lower()


HHC_COMPANY_TYPE = "infantry_battalion_hhc"


def _resolve_company_type(company_unit_name: str, requested_type: Optional[str]) -> tuple:
    """Slice 1G: an HHC must always use the HHC doctrine template,
    regardless of what company_type was requested -- applying a line-
    company (rifle platoon) template to a headquarters company would
    be actively wrong, not just incomplete. If the caller explicitly
    requested something else for an HHC, that's overridden and stated
    as a warning rather than silently ignored.

    Returns (resolved_type, override_warning_or_None).
    """
    if _is_headquarters_company(company_unit_name):
        if requested_type and requested_type != HHC_COMPANY_TYPE:
            return HHC_COMPANY_TYPE, (
                f"Requested company_type '{requested_type}' was overridden to "
                f"'{HHC_COMPANY_TYPE}' because this company is an HHC -- a line-"
                f"company template would be incorrect here."
            )
        return HHC_COMPANY_TYPE, None
    return requested_type or DEFAULT_COMPANY_TYPE, None


def generate_company_task_org_for(
    order: BNOrder,
    company_name: str,
    company_type: Optional[str] = None,
) -> CompanyTaskOrg:
    """Build a task org scoped to a single requesting company.

    company_type selects the doctrine template for subordinate
    structure (Slice 1G) -- defaults to the standard/IBCT rifle
    company. Raises UnknownCompanyError if company_name isn't an
    organic unit in the BN order, or UnknownCompanyTypeError (from
    doctrine.unit_templates) if company_type isn't a known template.

    An HHC-designated company always gets the HHC template (Slice 1G),
    regardless of company_type -- see _resolve_company_type().
    """
    company_unit = _find_organic_company(order, company_name)  # raises if unknown

    attached = _with_typical_capabilities(_scope_to_company(order.attached_units, company_name))
    detached = _with_typical_capabilities(_scope_to_company(order.detached_units, company_name))
    direct_support = _with_typical_capabilities(_scope_to_company(order.direct_support_assets, company_name))
    general_support = _with_typical_capabilities(_scope_to_company(order.general_support_assets, company_name))

    warnings: List[str] = []

    resolved_type, override_warning = _resolve_company_type(company_unit.name, company_type)
    if override_warning:
        warnings.append(override_warning)

    subordinate_structure = get_subordinate_structure(resolved_type)  # raises UnknownCompanyTypeError if unknown
    matched_detachments = _mark_detachments_in_structure(subordinate_structure, detached)

    all_source_elements = (
        order.attached_units
        + order.detached_units
        + order.direct_support_assets
        + order.general_support_assets
    )
    unattributed, misattributed = _unscopable(all_source_elements, order.organic_units)

    if unattributed:
        names = ", ".join(u.name for u in unattributed)
        warnings.append(
            f"{len(unattributed)} element(s) had no company attribution in the BN order "
            f"and were NOT scoped to {company_name} -- verify manually: {names}"
        )
    if misattributed:
        details = ", ".join(f"{u.name} (attributed to '{u.parent_unit}')" for u in misattributed)
        warnings.append(
            f"{len(misattributed)} element(s) are attributed to a unit that is not an organic "
            f"company in this BN order -- commonly the battalion itself. They were NOT scoped "
            f"to {company_name} and appear in NO company's task org -- verify manually: {details}"
        )
    if detached:
        names = ", ".join(u.name for u in detached)
        warnings.append(
            f"{len(detached)} element(s) have been DETACHED FROM {company_name}'s command: {names}"
        )
        unmatched = [d.name for d in detached if not any(d.name.strip().lower() in m.lower() or m.lower() in d.name.strip().lower() for m in matched_detachments)]
        if unmatched:
            warnings.append(
                f"Could not match {', '.join(unmatched)} against the doctrinal squad structure "
                f"by name -- verify manually which squad(s) this affects."
            )

    references = [f"BN Task Organization line -- {company_name} (organic)"]
    if attached or detached or direct_support or general_support:
        references.append(
            f"BN Task Organization line -- attachments/detachments/support relationships for {company_name}"
        )

    return CompanyTaskOrg(
        company_name=company_unit.name,
        organic=[company_unit],
        attached=attached,
        detached=detached,
        direct_support=direct_support,
        general_support=general_support,
        subordinate_structure=subordinate_structure,
        company_type=resolved_type,
        references=references,
        warnings=warnings,
    )
