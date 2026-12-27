# EARS Requirements

EARS — Easy Approach to Requirements Syntax — constrains requirements to a small set of
sentence patterns, so ambiguity becomes visible: if a requirement won't fit a pattern, it's
usually hiding a missing trigger, an unstated precondition, or two requirements wearing one
sentence.

Throughout, \<system\> is the *Company OPORD Generator*.

---

## Ingest & Task Organization (implemented — see `bn_taskorg_generator`)

**EARS-01** *(Event-driven)*
When a user provides a battalion order, the system shall extract organic, attached,
detached, direct support, and general support units.

*Correction note:* previously read "habitual support." Per FM 4-95, General Support (GS) is
the formal support relationship the grade sheet checks; "habitual" is only a recurring
pairing pattern, not a support relationship. Corrected in code — see `agent-design.md`.

**EARS-02** *(Unwanted behavior)*
If a requested company is not among the BN order's organic units, then the system shall
refuse the request and list the known organic companies.

**EARS-03** *(Unwanted behavior)*
If a company's designation indicates it is a Headquarters and Headquarters Company, then
the system shall apply the HHC doctrine template regardless of any other company type
requested, and shall report an override warning if a different type was explicitly
requested.

**EARS-04** *(Ubiquitous)*
The system shall keep confirmed capabilities (stated in the BN order) and typical
capabilities (inferred from unit type) in separate fields, and shall never merge them.

**EARS-05** *(Unwanted behavior)*
If neither the BN order nor a doctrine source states a specific quantity (e.g. vehicles per
platoon), then the system shall state that the quantity is unspecified rather than supply a
commonly-known number.

**EARS-06** *(Unwanted behavior)*
If a detachment's name matches more than one candidate in the doctrinal structure, then the
system shall flag every matching candidate for human review rather than selecting one.

## Doctrine sourcing

**EARS-07** *(Ubiquitous)*
The system shall cite the specific document, chapter, and section for every doctrine-derived
structural fact.

**EARS-08** *(Unwanted behavior)*
If a doctrine source is classified, FOUO, or CUI, then the system shall not ingest it.

## Pipeline sequencing (planned, pending build-out beyond Task Organization)

**EARS-09** *(State-driven)*
While an upstream paragraph (Situation, Threat, Blue Plan) has not been generated, the
system shall refuse to generate any paragraph that depends on it.

**EARS-10** *(Event-driven)*
When a user regenerates an earlier paragraph, the system shall clear every downstream
paragraph rather than leaving stale output in place.

**EARS-11** *(Ubiquitous)*
The system shall derive every fact in the Warning Order from the locked Situation, Threat,
and Blue Plan paragraphs, introducing no new facts.

**EARS-12** *(Event-driven)*
When a full draft is complete, the system shall present the student a list of absent
required grade-sheet elements (including missing graphics) — as a presence/absence flag, not
a score, and not a gate on assembly.

*Correction note:* previously read "run rubric compliance checking before final assembly,"
which asserted a sequencing gate we rejected. The flagger serves the student before briefing;
it does not gate the Final Orchestrator and does not assign points (scoring stays with the
instructor). See corrected US-09 / AC-09.

## Graphics safeguards

**EARS-13** *(Unwanted behavior)*
If information exists only in a graphic and the system cannot reliably read it, then the
system shall flag it for human review — stating that the graphic contains unextracted
information — rather than omit it from the analysis.

**EARS-14** *(Event-driven)*
When the system generates an operational graphic (task-org chart, COA sketch), it shall use
doctrinally-correct military symbology (echelon, branch, friendly/enemy/attached framing) per
ADP 1-02 / MIL-STD-2525, rather than a table or freehand sketch.

## Requirements that resisted the syntax

- *"The system shall produce a good OPORD."* Not measurable — replaced by the per-paragraph
  citation and locking requirements above, plus the (not yet defined) rubric-compliance
  checks.
- *"The system shall be fast."* No agreed target exists yet — see `non-goals.md`; latency
  is not currently a defined constraint for a draft tool with no live queue.
