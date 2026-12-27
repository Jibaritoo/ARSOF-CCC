"""
Doctrine/MTOE reference data (Slice 1G).

Static, version-controlled organizational templates -- NOT extracted
from any BN order. A BN order only states *changes* to task
organization (attachments, detachments); baseline internal structure
(how many platoons, how many squads, what major weapon systems they
carry) comes from doctrine, which changes rarely. This module is the
single source of truth for that baseline.

Sources (all unclassified, publicly releasable Army Techniques
Publications; structure below is encoded as data, not reproduced as
document text):

- ATP 3-21.10, "Infantry Rifle Company" (01 June 2026), Chapter 1,
  Section II, paragraphs 1-22 through 1-25, Figure 1-1.
  (Standard/IBCT rifle company.)
- ATP 3-21.11, "SBCT Infantry Rifle Company" (25 November 2020),
  Chapter 1, Section II, paragraphs 1-74, 1-77 through 1-81, Figure 1-1.
  (Stryker rifle company.)
- ATP 3-21.20, "Infantry Battalion" (28 December 2017), Chapter 1,
  Section II, paragraphs 1-84 through 1-105, Figures 1-2 through 1-4.
  (Battalion HHC: medical platoon, mortar platoon, scout platoon,
  sniper squad.)
- ATP 3-90.1, "Armor and Mechanized Infantry Company Team"
  (24 October 2023, incl. Change 1), Chapter 1, Section II,
  paragraphs 1-52 through 1-64, Figures 1-1 and 1-2.
  (Armor company, Mechanized Infantry company.)

Scope: organizational structure only (what elements exist, down two
echelons from company: platoon, then squad) and major capabilities
(crew-served weapons and above, vehicles, special capabilities).
Personnel/equipment strength counts are explicitly out of scope --
this project assumes 100% strength. Individual/personal weapons
(rifles, pistols, underslung grenade launchers) are excluded per
project scope (Slice 1H).

Known gap, stated rather than silently worked around: ATP 3-90.1
Chapter 1 Section II gives company -> platoon counts (e.g. HQ has 2
tanks/IFVs) but does not state how many tanks/IFVs are in each
platoon -- that lives in the platoon-level ATP, which wasn't part of
what was read for this slice. Platoon capability strings say so
explicitly rather than assume the commonly-known count.
"""

from __future__ import annotations

from typing import List

from ..models import Unit, UnitRelationship


class UnknownCompanyTypeError(ValueError):
    """Raised when a requested company_type has no doctrine template."""

    def __init__(self, company_type: str, known: List[str]):
        self.company_type = company_type
        self.known = known
        super().__init__(
            f"'{company_type}' has no doctrine template. Known types: {', '.join(known)}"
        )


def _rifle_platoon(name: str, mobility_capability: str) -> dict:
    """Standard/IBCT rifle platoon (ATP 3-21.10, para 1-24)."""
    return {
        "name": name,
        "echelon": "platoon",
        "capabilities": ["Javelin CCMS or M3 MAAWS", mobility_capability],
        "subordinates": [
            {"name": "1st Rifle Squad", "echelon": "squad", "capabilities": []},
            {"name": "2nd Rifle Squad", "echelon": "squad", "capabilities": []},
            {"name": "3rd Rifle Squad", "echelon": "squad", "capabilities": []},
            {"name": "Weapons Squad", "echelon": "squad", "capabilities": ["M240 machine gun (x2)"]},
        ],
    }


def _sbct_rifle_platoon(name: str) -> dict:
    """SBCT/Stryker rifle platoon (ATP 3-21.11, para 1-74, 1-77)."""
    return {
        "name": name,
        "echelon": "platoon",
        "capabilities": [
            "4x Stryker Infantry Carrier Vehicle (ICV; some variants: 30mm cannon or CROWS-J)"
        ],
        "subordinates": [
            {"name": "1st Rifle Squad", "echelon": "squad", "capabilities": []},
            {"name": "2nd Rifle Squad", "echelon": "squad", "capabilities": []},
            {"name": "3rd Rifle Squad", "echelon": "squad", "capabilities": []},
            {"name": "Weapons Squad", "echelon": "squad", "capabilities": []},
        ],
    }


def _tank_platoon(name: str) -> dict:
    """Armor company tank platoon (ATP 3-90.1, para 1-59). Vehicle
    count per platoon not specified in Ch.1 Sec.II -- see module note."""
    return {
        "name": name,
        "echelon": "platoon",
        "capabilities": ["M1-series Abrams tank -- quantity not specified in ATP 3-90.1 Ch.1 Sec.II"],
        "subordinates": [],
    }


def _ifv_platoon(name: str) -> dict:
    """Mechanized Infantry company IFV platoon (ATP 3-90.1, para 1-53).
    Vehicle count per platoon not specified in Ch.1 Sec.II -- see module note."""
    return {
        "name": name,
        "echelon": "platoon",
        "capabilities": ["Bradley Fighting Vehicle (IFV) -- quantity not specified in ATP 3-90.1 Ch.1 Sec.II"],
        "subordinates": [],
    }


_TEMPLATES: dict = {
    "infantry_rifle_company": {
        "source": "ATP 3-21.10 (01 Jun 2026), Ch.1 Sec.II, para 1-22 to 1-25, Fig 1-1",
        "subordinates": [
            {"name": "Company Headquarters Section", "echelon": "section", "capabilities": []},
            _rifle_platoon("1st Rifle Platoon", "Infantry Squad Vehicle (ISV) -- quantity not specified in ATP 3-21.10"),
            _rifle_platoon("2nd Rifle Platoon", "Infantry Squad Vehicle (ISV) -- quantity not specified in ATP 3-21.10"),
            _rifle_platoon("3rd Rifle Platoon", "Infantry Squad Vehicle (ISV) -- quantity not specified in ATP 3-21.10"),
            {
                "name": "Mortar Section",
                "echelon": "section",
                "capabilities": [],
                "subordinates": [
                    {"name": "1st Mortar Squad", "echelon": "squad", "capabilities": ["60mm mortar (M224/M224A1)"]},
                    {"name": "2nd Mortar Squad", "echelon": "squad", "capabilities": ["60mm mortar (M224/M224A1)"]},
                ],
            },
        ],
    },
    "sbct_infantry_rifle_company": {
        "source": "ATP 3-21.11 (25 Nov 2020), Ch.1 Sec.II, para 1-74, 1-77 to 1-81, Fig 1-1",
        "subordinates": [
            {"name": "Company Headquarters Section (CP)", "echelon": "section", "capabilities": []},
            _sbct_rifle_platoon("1st Rifle Platoon"),
            _sbct_rifle_platoon("2nd Rifle Platoon"),
            _sbct_rifle_platoon("3rd Rifle Platoon"),
            {
                "name": "Mortar Section",
                "echelon": "section",
                "capabilities": [],
                "subordinates": [
                    {
                        "name": "1st Mortar Squad",
                        "echelon": "squad",
                        "capabilities": ["120mm mortar (mounted)", "60mm mortar (dismounted)"],
                    },
                    {
                        "name": "2nd Mortar Squad",
                        "echelon": "squad",
                        "capabilities": ["120mm mortar (mounted)", "60mm mortar (dismounted)"],
                    },
                ],
            },
        ],
    },
    "infantry_battalion_hhc": {
        "source": "ATP 3-21.20 (28 Dec 2017), Ch.1 Sec.II, para 1-84 to 1-105, Fig 1-2 to 1-4",
        "subordinates": [
            {
                "name": "Company Headquarters",
                "echelon": "section",
                "capabilities": [],
            },
            {
                "name": "Battalion Medical Platoon",
                "echelon": "platoon",
                "capabilities": ["Role 1 medical treatment facility (battalion aid station)"],
                "subordinates": [
                    {"name": "Platoon Headquarters", "echelon": "section", "capabilities": []},
                    {
                        "name": "Treatment Squad (2 teams: Alpha, Bravo)",
                        "echelon": "squad",
                        "capabilities": ["Role 1 medical treatment (trauma + sick call)"],
                    },
                    {
                        "name": "Ambulance Squad (4 teams of 2 ambulances)",
                        "echelon": "squad",
                        "capabilities": ["Ground ambulance evacuation (up to 8 ambulances)"],
                    },
                ],
            },
            {
                "name": "Battalion Mortar Platoon",
                "echelon": "platoon",
                "capabilities": [],
                "subordinates": [
                    {"name": "Platoon Headquarters", "echelon": "section", "capabilities": []},
                    {"name": "Fire Direction Center Section", "echelon": "section", "capabilities": []},
                    {
                        "name": "1st Mortar Squad",
                        "echelon": "squad",
                        "capabilities": ["120mm or 81mm mortar (arms-room concept; one system at a time)"],
                    },
                    {
                        "name": "2nd Mortar Squad",
                        "echelon": "squad",
                        "capabilities": ["120mm or 81mm mortar (arms-room concept; one system at a time)"],
                    },
                    {
                        "name": "3rd Mortar Squad",
                        "echelon": "squad",
                        "capabilities": ["120mm or 81mm mortar (arms-room concept; one system at a time)"],
                    },
                    {
                        "name": "4th Mortar Squad",
                        "echelon": "squad",
                        "capabilities": ["120mm or 81mm mortar (arms-room concept; one system at a time)"],
                    },
                ],
            },
            {
                "name": "Battalion Scout Platoon",
                "echelon": "platoon",
                "capabilities": [],
                "subordinates": [
                    {"name": "Platoon Headquarters", "echelon": "section", "capabilities": []},
                    {"name": "1st Scout Squad (6 personnel)", "echelon": "squad", "capabilities": []},
                    {"name": "2nd Scout Squad (6 personnel)", "echelon": "squad", "capabilities": []},
                    {"name": "3rd Scout Squad (6 personnel)", "echelon": "squad", "capabilities": []},
                ],
            },
            {
                "name": "Battalion Sniper Squad",
                "echelon": "squad",
                "capabilities": [
                    "3x long-range sniper rifle system",
                    "3x standard sniper rifle system",
                ],
                "subordinates": [
                    {"name": "1st Sniper Team (3 personnel)", "echelon": "team", "capabilities": []},
                    {"name": "2nd Sniper Team (3 personnel)", "echelon": "team", "capabilities": []},
                    {"name": "3rd Sniper Team (3 personnel)", "echelon": "team", "capabilities": []},
                ],
            },
        ],
    },
    "armor_company": {
        "source": "ATP 3-90.1 (24 Oct 2023, incl. C1), Ch.1 Sec.II, para 1-59 to 1-64, Fig 1-2",
        "subordinates": [
            {
                "name": "Company Headquarters",
                "echelon": "section",
                "capabilities": ["2x M1-series Abrams tank (Commander, XO)"],
            },
            _tank_platoon("1st Tank Platoon"),
            _tank_platoon("2nd Tank Platoon"),
            _tank_platoon("3rd Tank Platoon"),
        ],
    },
    "mechanized_infantry_company": {
        "source": "ATP 3-90.1 (24 Oct 2023, incl. C1), Ch.1 Sec.II, para 1-53 to 1-58, Fig 1-1",
        "subordinates": [
            {
                "name": "Company Headquarters",
                "echelon": "section",
                "capabilities": ["2x Bradley Fighting Vehicle (Commander, XO)"],
            },
            _ifv_platoon("1st IFV Platoon"),
            _ifv_platoon("2nd IFV Platoon"),
            _ifv_platoon("3rd IFV Platoon"),
        ],
    },
}

DEFAULT_COMPANY_TYPE = "infantry_rifle_company"


def known_company_types() -> List[str]:
    return list(_TEMPLATES.keys())


def _build_unit(spec: dict) -> Unit:
    return Unit(
        name=spec["name"],
        echelon=spec.get("echelon"),
        relationship=UnitRelationship.ORGANIC,
        capabilities=list(spec.get("capabilities", [])),
        subordinates=[_build_unit(s) for s in spec.get("subordinates", [])],
    )


def get_subordinate_structure(company_type: str = DEFAULT_COMPANY_TYPE) -> List[Unit]:
    """Return a fresh Unit tree for the given company type's standard
    subordinate structure (platoons -> squads). Built new on every
    call so callers can freely mutate the result without affecting
    the template or other callers.
    """
    template = _TEMPLATES.get(company_type)
    if template is None:
        raise UnknownCompanyTypeError(company_type, known=known_company_types())
    return [_build_unit(s) for s in template["subordinates"]]


def get_source(company_type: str = DEFAULT_COMPANY_TYPE) -> str:
    template = _TEMPLATES.get(company_type)
    if template is None:
        raise UnknownCompanyTypeError(company_type, known=known_company_types())
    return template["source"]
