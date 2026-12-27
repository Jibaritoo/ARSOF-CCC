# Acceptance Criteria

Given/When/Then criteria for the stories in `user-stories.md`. Criteria mapped to
already-implemented, tested behavior are marked **[Implemented]** with a pointer to the
actual test. Criteria describing not-yet-built pipeline behavior are marked **[Planned]**
— these define what "done" will mean once built; they are not currently enforced by any
code, and should not be read as if they were.

---

## Task Organization (built)

### AC-01 — Unknown company gives a clear error, not silence [Implemented] (US-03)
**Given** a BN order with organic companies A, B, C, HHC
**When** a user requests a task org for company "Z"
**Then** the system raises a clear error listing the known companies, rather than returning
an empty result.
*Test:* `tests/test_personalization.py::test_unknown_company_raises_clear_error`

### AC-02 — HHC never gets a rifle-company structure [Implemented] (US-04)
**Given** a BN order where "HHC" is one of the organic companies
**When** a user requests HHC's task organization
**Then** the system returns the HHC doctrine template (medical/mortar/scout/sniper
platoons), never the rifle-company template, even if a different company_type is
explicitly requested.
*Test:* `tests/test_personalization.py::test_hhc_gets_real_battalion_hhc_structure_not_line_company_template`

### AC-03 — Confirmed and typical capabilities never merge [Implemented] (US-02, US-05)
**Given** an attached Engineer Squad with no explicit capability stated in the BN order
**When** its task organization entry is rendered
**Then** the output shows a "typical, unconfirmed" capability suggestion in a visibly
separate label from the (empty) confirmed capabilities field.
*Test:* `tests/test_text_generator.py::test_markdown_separates_confirmed_from_typical_capabilities`

*Forward note:* once synthesis agents exist, a third tier (Recommended) joins Confirmed and
Typical — see ADR-005. The "never merge" rule extends to all three: each tier stays visibly
distinct.

### AC-05b — Company personnel and capability counts are stated [Planned] (US-05b)
**Given** a company whose doctrine template and BN order provide personnel and equipment data
**When** the task organization is rendered
**Then** the output explicitly states personnel totals (total / officers / enlisted),
weapons, vehicles, and major capabilities — assuming 100% strength — because these are the
numbers the grade sheet's Task Org block checks.
*Notes:* Counts are in scope (`goals.md` G-5); "100% strength" is a readiness assumption, not
an exclusion of numbers. Not all count data is modeled in the templates yet, so this is
[Planned] pending the counts build-out.

### AC-04 — Ambiguous detachment matches flag all candidates, not one guess [Implemented]
**Given** a detached "Weapons Squad" with no platoon specified, in a company whose doctrine
template has three identically-named weapons squads (one per platoon)
**When** the system attempts to mark the detachment against the doctrinal structure
**Then** ALL three candidate squads are flagged for human review, not just one guessed
match.
*Test:* `tests/test_personalization.py::test_ambiguous_squad_name_flags_all_candidates_not_a_guess`

### AC-05 — Direct and general support are flagged independently [Implemented*]
**Given** a BN order with direct support assets but no general support assets for a
company
**When** validation runs
**Then** a missing-general-support flag is raised even though direct support is present —
never treated as an either/or.
*Test:* `tests/test_attachments_and_support.py::test_missing_only_general_support_still_flags_it`

*\*Correction pending:* the code currently tracks "habitual support," which is doctrinally
wrong — per FM 4-95, **General Support (GS)** is the formal support relationship (graded on
the SOF CCC sheet as "Direct/General Support"), while "habitual" is only a recurring pairing
pattern, not a support relationship. When the GS fix lands (see `agent-design.md` → "Known
correction: General Support, not Habitual"), this AC and its test rename from "habitual" to
"general support." Written here in the corrected form so the acceptance criteria never
endorse the error.

---

## Pipeline architecture (planned)

### AC-06 — Downstream paragraphs cannot generate before upstream ones are locked [Planned] (US-06)
**Given** General Situation has not yet been generated
**When** a request is made to generate Threat Assessment
**Then** the system refuses, rather than generating Threat Assessment against missing or
default Situation data.

### AC-07 — Regenerating an earlier paragraph clears every downstream paragraph [Planned] (US-08)
**Given** a complete draft through Blue Plan
**When** a user explicitly regenerates General Situation
**Then** Threat Assessment, Blue Plan, and Warning Order are all cleared and marked
not-yet-generated — never silently left in place against the old Situation.

### AC-08 — Warning Order is derived only from locked data [Planned] (US-07)
**Given** Situation, Threat, and Blue Plan are all locked
**When** Warning Order generation runs
**Then** every fact in the WARNO traces to one of those three locked paragraphs — the WARNO
agent introduces no new facts of its own.

### AC-09 — Rubric flagger surfaces missing elements to the student [Planned] (US-09)
**Given** a complete draft
**When** the Rubric Compliance flagger runs
**Then** it lists which required grade-sheet elements are absent (and which required
graphics are missing), presented to the *student* so they can fix gaps before briefing — it
does **not** assign a score and does **not** gate assembly.
*Notes:* Corrected from an earlier framing that made this an instructor-facing pass/fail gate
run before assembly. The agent is a presence/absence flagger; scoring stays with the
instructor, who grades live off the brief (see `goals.md` G-3, corrected US-09).

### AC-10 — A graphic-only fact is never silently dropped [Planned] (US-08c)
**Given** the BN order carries information that appears only in a graphic (not in the text)
**When** the tool processes that graphic
**Then** it either extracts the information with its confidence flagged, or explicitly states
"there is information in this graphic I could not extract — review it yourself" — it never
produces text analysis that silently omits what only the graphic showed.
*Notes:* This is the non-negotiable graphics principle (see `agent-design.md` → Graphics).
Reading tactical graphics reliably is experimental and unproven; this AC governs the honesty
of the failure mode, not the success rate of the read.

### AC-11 — Generated graphics use correct military symbology [Planned] (US-08b)
**Given** a completed task organization (or COA) for a company
**When** the tool generates its graphic
**Then** the output uses doctrinally-correct symbols (echelon, branch, friendly/enemy/
attached framing) per ADP 1-02 / MIL-STD-2525 — not a table or freehand sketch.
*Notes:* The Slice 1J upgrade. Testable against the Cut Sheet's Slide 3 as ground truth. The
current PPTX generator produces a table and does NOT satisfy this yet.
