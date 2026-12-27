# Slice 1K — Assemble Personalized Task Organization for Requesting Unit

**Status:** Implemented

## Name / Scope
Prompt the user for which company they are, and generate a task
organization scoped to *that company only* — not the whole battalion —
including its doctrinal subordinate structure and capabilities. This
is the final assembly step: takes ingestion output (Slices 1A/1B/1C/
1D/1E/1F) plus reference data (Slices 1G/1H) and produces the one
thing a company commander actually needs to read.

## Acceptance Criteria
- If `--company` isn't provided on the CLI, the user is interactively
  prompted for it.
- If the requested company doesn't match any organic unit in the BN
  order, the user gets a clear error listing the valid companies.
- The generated task org for company X includes: X itself (organic)
  plus its doctrinal subordinate structure (Slice 1G), only the
  attached/detached/direct-support/general-support elements
  specifically tied to X, and both confirmed and typical capabilities
  (Slice 1H) for each element.
- Elements that can't be confidently attributed to any company are
  surfaced as a warning, not silently dropped or silently included.
  This covers **two distinct cases**, both of which must warn:
  1. The element has no attribution at all (`parent_unit` is empty).
  2. The element is attributed to something that isn't a known organic
     company — most commonly the battalion itself (e.g. a Direct
     Support artillery battery listed as "DS to 4-23"). A non-empty
     `parent_unit` is *not* evidence that an element was successfully
     scoped; if it matches no organic unit, the element reaches no
     company's output and must be flagged the same as case 1.
  The case-2 warning must name the unrecognized parent it was
  attributed to, since "attributed to the battalion" is materially
  different information for a commander than "attributed to nothing."
- Elements detached FROM X are stated explicitly ("DETACHED FROM
  X's command") — not left as a neutral list entry a reader could
  miss the significance of.

## Test Targets
- Requesting a known company returns only that company's own organic
  entry plus elements attributed to it, plus its doctrinal structure.
- Elements attributed to a *different* company are excluded.
- Command relationship (OPCON/TACON/ADCON) survives scoping.
- Direct support and general support are scoped independently.
- Unattributed elements (no `parent_unit`) produce a warning.
- An element attributed to a non-organic parent (e.g. the battalion)
  produces a warning naming that parent, and does not appear in any
  company's scoped lists.
- Support assets attributed to the battalion are covered by this, not
  just attachments — direct support and general support both.
- A detachment from the requesting company's own command produces an
  explicit "DETACHED FROM" warning, not just a list entry.
- Requesting an unknown company raises a clear, catchable error.

## Dependencies
Slices 1A, 1B, 1C, 1D (parsed units), Slice 1G (doctrine structure),
Slice 1H (capabilities).

## Implementation
`taskorg/generation/personalize.py` — `generate_company_task_org_for()`,
`UnknownCompanyError`

## Tests
`tests/test_personalization.py`
