# Slice 1G — Doctrine Templates (Subordinate Unit Hierarchy + Attached Unit Types)

**Status:** Implemented — sourced from user-provided doctrine

*(Consolidates what were tracked as three separate slices — rifle
company structure, HHC structure, and Armor/Mech company structure —
since they all share one mechanism, `unit_templates.py`, and are all
"static reference knowledge, not extracted from any order." Kept as
one slice with multiple templates rather than one slice per template.)*

## Name / Scope
Show a requesting company's own subordinate structure two echelons
down (platoons, squads), AND give attached units of a known type
(e.g. an OPCON tank platoon) their own doctrinal capabilities. Neither
of these comes from the BN order — the order only states *changes* to
task organization (attachments/detachments), never baseline internal
structure. Baseline structure comes from doctrine/MTOE, which changes
rarely and is treated as static reference data checked into the
system, not re-derived or re-uploaded per run.

## Sources
All unclassified, publicly releasable ATPs. Structure encoded as data
(not reproduced as document text); only organizational facts are
captured, not surrounding narrative.

- **ATP 3-21.10**, *Infantry Rifle Company* (01 Jun 2026), Ch.1 Sec.II,
  para 1-22–1-25, Fig 1-1 → `infantry_rifle_company` (IBCT/standard)
- **ATP 3-21.11**, *SBCT Infantry Rifle Company* (25 Nov 2020), Ch.1
  Sec.II, para 1-74, 1-77–1-81, Fig 1-1 → `sbct_infantry_rifle_company`
- **ATP 3-21.20**, *Infantry Battalion* (28 Dec 2017), Ch.1 Sec.II,
  para 1-84–1-105, Fig 1-2–1-4 → `infantry_battalion_hhc`
- **ATP 3-90.1**, *Armor and Mechanized Infantry Company Team*
  (24 Oct 2023, incl. C1), Ch.1 Sec.II, para 1-52–1-64, Fig 1-1–1-2
  → `armor_company`, `mechanized_infantry_company`

## Acceptance Criteria
- A rifle company's task org output lists its standard subordinate
  platoons, and each platoon's standard subordinate squads.
- An HHC-designated company gets its own doctrinally accurate
  structure (Medical/Mortar/Scout Platoons, Sniper Squad) — the
  rifle-company template is never applied to it, even by accident.
  Auto-detected from "HHC" in the designation; an explicitly requested
  wrong type is overridden with an explicit warning, not silently
  ignored.
- An attached unit whose type matches a real template (`armor_company`,
  `mechanized_infantry_company`) gets that template's real, cited
  capabilities instead of Slice 1H's generic guess.
- Strength/personnel/equipment counts are explicitly out of scope —
  this project assumes 100% strength.
- If a company's actual structure differs from the standard template
  (e.g. a squad-level element already appears in the BN order's
  Detached list), the template output and the BN-order-derived data
  must not silently contradict each other. Name matching is heuristic
  and can be ambiguous (e.g. every platoon has an identically named
  "Weapons Squad") — when ambiguous, ALL matching candidates are
  flagged for human review rather than guessing one.
- Requesting an unsupported company type produces a clear error, not a
  silently empty structure.
- Honest gaps stated, never silently worked around: ATP 3-90.1 gives
  company-level HQ vehicle counts but not per-platoon counts; ATP
  3-21.10 doesn't state ISV quantity per platoon. Capability strings
  say "quantity not specified" rather than guessing a commonly-known
  number.

## Test Targets
- `infantry_rifle_company`: 3 rifle platoons (each 3 rifle squads + 1
  weapons squad) + mortar section (2 squads) + HQ section.
- `sbct_infantry_rifle_company`: Stryker variant structure.
- `infantry_battalion_hhc`: Medical/Mortar/Scout Platoons + Sniper
  Squad; mortar platoon has exactly 4 squads; sniper squad has 3 teams
  + both weapon-count capabilities; does NOT contain rifle platoons.
- `armor_company` / `mechanized_infantry_company`: 3 platoons each; HQ
  vehicle counts confirmed; platoon vehicle quantity explicitly marked
  unspecified.
- Weapons squad and mortar squad entries carry their weapon system as
  a capability; rifle squads carry none.
- A detached unit whose name matches a template squad name is flagged
  on that squad; ambiguous matches flag all candidates.
- Requesting a non-HHC company_type for an HHC is overridden with a
  warning; a line company in the same order is unaffected.
- An unknown company type raises a clear, catchable error.

## Dependencies
Slice 1K (assembly consumes this), Slice 1C (detached units, for
cross-referencing), Slice 1H (capabilities — same field family, and
the fallback for unit types with no real template here).

## Implementation
`taskorg/doctrine/unit_templates.py`

## Tests
`tests/test_doctrine_templates.py`, `tests/test_personalization.py`

## Remaining gaps
- Stryker Battalion (ATP 3-21.21) and Combined Arms Battalion
  (ATP 3-90.5) HHC variants were uploaded alongside ATP 3-21.20 but
  not yet processed.
- Only Armor/Mech company types are modeled as attached-unit templates;
  other branches (Field Artillery battery, Engineer platoon, etc.)
  still fall back to Slice 1H's generic common-knowledge guess.
