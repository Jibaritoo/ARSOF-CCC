# Slice 1H — Major Capabilities (Confirmed + Typical)

**Status:** Implemented

## Name / Scope
Task organization should surface major capabilities each element
brings — crew-served weapons and above, vehicles, and special
capabilities (MICLIC, UAS, sniper systems, breaching equipment,
detection dogs, etc.). Individual/personal weapons are out of scope.

Two distinct sources of this information, kept strictly separate:
1. **Confirmed** (`Unit.capabilities`) — only what the BN order
   explicitly states. Never inferred. This is this slice's original
   scope and its rule doesn't change.
2. **Typical** (`Unit.typical_capabilities`) — "common knowledge"
   about what a unit of this general type usually brings (e.g. an
   engineer squad typically brings breaching/demolition equipment), the
   same way Slice 1G's doctrine templates encode common knowledge about
   organic structure. This is general Army knowledge, not sourced from
   a specific cited document the way Slice 1G's ATP citations are —
   presented and rendered as advisory/unconfirmed, never merged into
   the confirmed list, and never used to silently fill a gap in
   `capabilities`.

## Acceptance Criteria
- Organic subordinate elements (platoons, squads) carry the major
  capabilities doctrine assigns them, sourced from Slice 1G's templates.
- Attached/detached/support elements carry *confirmed* capabilities
  only when the BN order actually states them.
- Attached/detached/support elements are additionally annotated with
  *typical* capabilities based on a keyword match against their name
  (e.g. "engineer," "scout," "sniper," "UAS") — clearly and separately
  labeled as unconfirmed in every rendering (text, PPTX).
  Confirmed and typical never appear merged into one undifferentiated
  list anywhere in the output.
- A unit with no keyword match gets an empty typical_capabilities list
  — not a forced guess.
- Standard Army **branch abbreviations** are matched as well as the
  spelled-out branch name, since real orders designate units by
  abbreviation far more often than by full word (e.g. "12 EN Squad
  1/A", "CA Team 251", "D/1-23 AR"). An abbreviation is matched as a
  whole word only, so it can't fire on a substring of an unrelated
  word. This has been a recurring defect class — "AR", "EN", and "CA"
  were each missed independently — so new branch entries should be
  added with both forms from the start.

## Test Targets
- A doctrine-templated weapons squad carries its machine gun
  capability; a doctrine-templated rifle squad carries none.
- An attached unit with a parenthetical capability note in the BN
  order has that captured in `Unit.capabilities` (confirmed).
- An attached "Engineer Squad" with no explicit capability note still
  gets typical capabilities suggested (e.g. breaching/demolition),
  via `Unit.typical_capabilities`, clearly separate from `capabilities`.
- Branch abbreviations resolve to the same capability as the spelled-
  out branch: "EN" → engineer (breaching/demolition), "CA" → civil
  affairs (civil-military liaison), "AR" → armor.
- A word merely *containing* a branch abbreviation does not match it
  (e.g. "Enabler Section" must not match "EN").
- Rendered markdown/PPTX shows confirmed and typical capabilities in
  visibly distinct sections/labels — never combined into one line
  without indicating which is which.

## Dependencies
Slice 1G (doctrine templates provide organic capabilities), Slice 1B/1D
(extraction provides BN-order-stated capabilities).

## Implementation
- `taskorg/models.py` — `Unit.capabilities`, `Unit.typical_capabilities`
- `taskorg/ingestion/extractor.py` — trailing parenthetical capture (confirmed)
- `taskorg/doctrine/common_capabilities.py` — keyword → typical capability lookup
- `taskorg/generation/personalize.py` — applies typical-capability lookup
- `taskorg/generation/text_generator.py`, `pptx_generator.py` — render both, labeled

## Tests
`tests/test_extractor.py`, `tests/test_doctrine_templates.py`,
`tests/test_common_capabilities.py`, `tests/test_text_generator.py`
