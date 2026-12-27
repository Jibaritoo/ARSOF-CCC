# Architecture Decision Records

> **ADR-001 is a reference example — not a Company OPORD Generator decision.** It is the
> completed instructor demo from *B.4 Activity: ADR Answer Guide*, documenting a different
> system (an Incident Handoff Summarizer). Kept here as the template and worked example for
> how ADRs in this repository should be written. Real project decisions start at ADR-002.

---

## ADR-001: Use the approved LLM gateway vs. direct model API calls

**Status:** Accepted
**System:** Incident Handoff Summarizer (instructor demo)

### Context

The handoff summarizer needs to call an LLM. We can use the section's approved LLM gateway
— which adds ~200ms latency but handles auth, logging, rate limiting, and the handling rule
— or call the model API directly, which is faster but leaves us owning all the operational
concerns.

### Decision

**Use the approved LLM gateway.**

### Options considered

#### Option A — Approved gateway *(chosen)*

Route all LLM calls through the section's approved gateway.

| | |
| --- | --- |
| **Pros** | Handling rule met; audit trail built in; no API key management; rate limiting included; better audit evidence |
| **Cons** | Added latency (~200ms); less model choice; dependency on the gateway team's availability and response-time standards |

#### Option B — Direct API

Call the model provider's API directly from the summarizer service.

| | |
| --- | --- |
| **Pros** | Lower latency (~200ms savings); more model flexibility; no dependency on the gateway team |
| **Cons** | Must build our own logging and handling controls, API key rotation, and audit trail — an estimated 2–3 sprints of work plus ongoing maintenance |

### Rationale

The 200ms latency penalty is acceptable — we are still under our 3s budget, with margin.
Building our own handling and audit layer would cost 2–3 sprints and create an ongoing
maintenance burden. The gateway team has response-time standards we can rely on.

### Consequences

- We accept a dependency on the gateway team's uptime and model availability.
- We lose the ability to switch models quickly if a better option becomes available.

### Revisit triggers

- Gateway latency consistently exceeds 1s.
- We need a model the gateway does not support.
- The gateway team's response-time standard drops below 99.9%.

---

## ADR-002: Sequential Paragraph Generation with Locked Upstream Inputs

**Status:** Accepted
**System:** Company OPORD Generator

### Context

The four domain paragraphs that produce original content have real doctrinal dependencies,
not just a convenient build order: Task Organization feeds General Situation's Area of
Influence; General Situation feeds Threat Assessment; both feed Blue Plan, whose friendly
scheme of maneuver is developed *in reaction to* the threat COA, not independently — see
`agent-design.md`. Warning Order is downstream of all four but is a distillation rather than
an independently-authored paragraph (see ADR-003), and is locked the same way once produced.
If a human edits an earlier paragraph after downstream agents have already consumed it, the
system needs a policy for what happens to the now-stale downstream work.

### Decision

**Lock earlier paragraphs once downstream generation has begun.** The tool produces a
complete draft in one sequential pass; human review and editing happens *after* the full
draft is produced, outside the tool. Redoing an earlier paragraph mid-process requires an
explicit "regenerate from here" action that visibly reruns every downstream paragraph —
never a silent in-place patch.

### Options considered

#### Option A — Auto re-run downstream on every upstream edit

| | |
| --- | --- |
| **Pros** | Downstream output always reflects the latest upstream state |
| **Cons** | Unpredictable scope — could trigger sweeping regeneration the user didn't ask for; expensive and surprising |

#### Option B — Flag downstream sections "possibly stale," require human re-confirmation

| | |
| --- | --- |
| **Pros** | Cheaper than full auto-regeneration; keeps a human in the loop on what changed |
| **Cons** | Adds staleness-tracking complexity that doesn't earn its keep, given review happens post-draft anyway, outside the tool |

#### Option C — Lock; explicit regenerate-from-here *(chosen)*

| | |
| --- | --- |
| **Pros** | Matches actual product intent — one solid draft handed off, not a live collaborative editor. Matches real MDMP discipline: a planner doesn't quietly redo IPB after COA development without deliberately restarting what depends on it |
| **Cons** | Discarding and regenerating everything downstream is a real cost the user has to accept when they choose to redo an earlier paragraph |

### Rationale

The real intent of this project is to serve as a 99% draft that a student or commander
takes and runs with — reviews, edits, uses as they please, outside the tool. That framing
means there's no ongoing live-editing session for staleness-tracking (Option B) to protect;
review happens after the tool's job is done. Option C also mirrors actual planning
discipline: paragraphs are supposed to be synchronized, and treating an upstream edit as a
deliberate, visible restart — not a silent patch — is the correct doctrinal analogy, not
just an engineering convenience.

### Consequences

- No staleness-tracking system needed for v1. Simpler mental model.
- The cost of redoing an earlier paragraph (discard-and-regenerate everything downstream)
  is real and the user should feel it, not have it hidden from them.

### Revisit triggers

- If this evolves from a draft-then-handoff tool into a live, multi-session collaborative
  editor, revisit toward Option B — discarding downstream work becomes more expensive once
  people are actively working inside the tool over time rather than handing off once.

---

## ADR-003: Warning Order as Post-Hoc Distillation, Not an Independent Agent

**Status:** Accepted
**System:** Company OPORD Generator

### Context

A real Warning Order exists to initiate movement for subordinate units — it's issued early
and rough, trading completeness for speed, because units need to start moving/prepping
before the full OPORD exists. This tool, however, is not issuing orders to real units in
real time; it produces a 99% draft for later human review (see ADR-002). The question was
whether the WARNO agent should run independently (possibly in parallel with the other
domain agents, mimicking real-world timing) or be derived from their locked output.

### Decision

**The Warning Order agent runs after Blue Plan is locked and is a distillation, not an
independently-authored paragraph.** It compresses the already-locked Situation, Threat, and
Blue Plan output into the quick 5 W's, introducing no facts of its own.

### Options considered

#### Option A — Independent WARNO agent, generated early or in parallel

| | |
| --- | --- |
| **Pros** | Mirrors real-world WARNO timing (issued early, ahead of the full OPORD) |
| **Cons** | Risks a WARNO that contradicts the final OPORD, since it would be authored before — or independently of — the paragraphs it's meant to summarize |

#### Option B — Distillation from locked Situation + Threat + Blue Plan *(chosen)*

| | |
| --- | --- |
| **Pros** | Guarantees alignment by construction — the WARNO cannot drift from the OPORD because it's derived from the same locked data, not independently authored |
| **Cons** | Sacrifices real-world WARNO timing fidelity; this tool cannot produce a WARNO ahead of the full picture the way a live TOC would |

### Rationale

The thing that makes a real WARNO valuable — speed at the cost of completeness — isn't
actually a value this tool needs to deliver, because nobody downstream is sitting idle
waiting on this artifact to start moving. What the tool does need is to not teach a student
something wrong, and a WARNO that's a guess-ahead of an OPORD that later turns out different
does exactly that. For a training-draft tool, guaranteed alignment is the correct trade.

### Consequences

- The Warning Order agent has no data model of its own beyond a distillation/summarization
  step over the three locked paragraphs — see `data-model.md`.
- If this tool is ever aimed at live TOC use instead of schoolhouse drafting, this decision
  should be revisited; the calculus flips once WARNO speed genuinely matters to real units.

### Revisit triggers

- The tool's purpose expands beyond schoolhouse/training drafting into live operational
  use, where WARNO timing has real operational consequences.

---

## ADR-004: Distributed Graphics Generation with Shared Theme and Assembly-Only Orchestrator

**Status:** Accepted
**System:** Company OPORD Generator

### Context

Each domain agent (Task Organization, General Situation, Threat Assessment, Blue Plan)
produces its own graphics (e.g. Task Org's PowerPoint table, Threat's COA sketch, Blue
Plan's scheme-of-maneuver graphics). The question was whether each agent should own its own
graphic generation, or whether one agent at the very end should generate all graphics after
every domain's text content is produced.

### Decision

**Each domain agent owns and generates its own graphics, using a shared, thin styling
module for visual consistency. The Final Orchestrator's graphics role is assembly —
sequencing already-built slides into one deck — not generation.**

### Options considered

#### Option A — Each agent generates its own graphics independently *(chosen, refined)*

| | |
| --- | --- |
| **Pros** | The agent with full domain context produces the most accurate graphic; matches this project's existing pattern (Task Organization's `personalize.py` + `pptx_generator.py`); enables independent testing and development per agent |
| **Cons** | Risk of visual-style drift across agents built at different times, unless mitigated |

#### Option B — One agent generates all graphics at the end, from all domains' data

| | |
| --- | --- |
| **Pros** | Single point of control for visual consistency; can see the whole deck at once for layout/flow |
| **Cons** | Creates a "god object" renderer that must understand every domain's data model in depth; couples all five agents' internals to one shared component; harder to test/maintain incrementally |

### Rationale

Precision was the deciding factor: the agent that reasoned through a domain's content is
best positioned to render it correctly, and centralizing generation would require a single
component to deeply understand five different domains' data models. The main risk of pure
distributed generation — visual inconsistency — is solved without sacrificing precision by
adding a shared theme module (fonts, colors, standard box/table styles) that every agent
imports, and by keeping the orchestrator's job explicitly to sequencing rather than
authoring.

### Consequences

- A shared `pptx_theme.py`-equivalent module needs to exist and be adopted by every
  graphics-producing agent, not just Task Organization.
- The Final Orchestrator's implementation stays deliberately "dumb" — it should never need
  to import or understand another agent's data model deeply enough to generate content
  itself.

### Revisit triggers

- If cross-referencing between sections' graphics becomes a real requirement (e.g. Blue
  Plan's scheme of maneuver needing to visually reference Threat's COA sketch on the same
  slide), revisit toward a more centralized composition step — though likely still
  assembly-based rather than full regeneration.

---

## ADR-005: Three-Tier Fact Labeling (Confirmed / Typical / Recommended), with Recommended Split into Hard Constraints, Structured Analysis, and Open Recommendation

**Status:** Accepted
**System:** Company OPORD Generator

### Context

Task Organization's existing Confirmed/Typical split (see `data-model.md`) covers
extraction — facts either stated in the BN order/doctrine, or a generic common-knowledge
guess. Once agents beyond Task Organization begin doing synthesis (developing a scheme of
maneuver, predicting a threat COA), neither label fits: a COA is not "confirmed" (nothing
confirms an original judgment call) and it is not a generic "typical" guess either. Left
unaddressed, synthesized output risks being presented with the same false certainty as an
extracted fact — undermining the whole "know what to verify" premise the two-tier system
was built for.

A related question surfaced in the same discussion: within a scheme of maneuver, how much
is genuinely open judgment versus doctrinally prescribed? Doctrine is largely prescriptive
on *how* a task gets executed (movement techniques, breach mechanics, support-by-fire
employment) — the real gray zone is narrower than "the whole COA is a judgment call": it's
specifically *which* key terrain, *what* sequence, *what* axis, *what* phasing, among
several doctrinally valid options.

### Decision

**Add a third label, Recommended, for synthesized output — explicitly framed as a proposal
for the commander/student to accept, modify, or reject, never presented with Confirmed's
certainty.** Within Recommended, decompose the reasoning into three layers, only the last of
which is genuinely open:

1. **Hard constraints** — higher HQ's stated boundaries/intent, given control measures,
   actual task organization/capabilities. All Confirmed-tier inputs, non-negotiable.
2. **Structured analysis** — disciplined judgment applying a known framework (OAKOC/IPB,
   threat weapon-employment doctrine) to the hard constraints. Judgment, but checkable
   against the framework — e.g. "did the analysis correctly identify the terrain dominating
   the only vehicle avenue into the objective" is a checkable claim even though it required
   judgment to answer.
3. **Open recommendation** — the actual COA choice: which key terrain, what sequence, what
   axis, what phasing. Genuinely originated, not derivable from the constraints or analysis
   alone, and the only layer of the three where "Recommended" carries real interpretive
   latitude.

This decomposition is not just a labeling scheme — it's structurally the same shape as the
What/So What/Therefore analytical chain (see `agent-design.md`): hard constraints ≈ What,
structured analysis ≈ So What, open recommendation ≈ Therefore. Every Recommended-tier
output must cite which hard constraints and which structured-analysis conclusions it drew
on, the same way a real staff estimate shows its work.

### Options considered

#### Option A — Keep only Confirmed/Typical; treat synthesized output as an extension of Typical

| | |
| --- | --- |
| **Pros** | No new label to design or maintain |
| **Cons** | Conflates "generic keyword guess with no reasoning behind it" with "a genuinely reasoned COA" — misleading about how much judgment actually went into the output |

#### Option B — Three tiers, Recommended treated as a single undifferentiated label

| | |
| --- | --- |
| **Pros** | Simpler than the three-layer decomposition |
| **Cons** | Loses the distinction between doctrinally-prescribed mechanics (barely debatable) and genuinely open choices (the real gray zone) — makes the whole COA look equally uncertain when most of it isn't |

#### Option C — Three tiers, Recommended decomposed into hard constraints / structured analysis / open recommendation *(chosen)*

| | |
| --- | --- |
| **Pros** | Matches how this is actually graded (What/So What/Therefore); makes clear how much of a COA is genuinely a judgment call versus doctrinally settled; gives Rubric Compliance a checkable structure instead of an unstructured "is this analysis good" |
| **Cons** | More design work up front; requires every synthesis-producing agent to structure its reasoning this way, not just produce a paragraph |

### Rationale

The instructor's own grading standard (What/So What/Therefore, traced through to whether a
threat conclusion is addressed downstream) already implies this structure — building the
data model to match it isn't extra complexity, it's aligning with a standard that already
exists rather than inventing a simpler one that doesn't fit how the output actually gets
judged.

### Consequences

- Every synthesis-producing agent (Threat Assessment, Blue Plan) needs to structure its
  output as hard-constraint/structured-analysis/open-recommendation triples, not free text.
- Rubric Compliance's design should assume this structure exists to check against, rather
  than parsing unstructured prose after the fact.

### Revisit triggers

- If a synthesis task doesn't decompose cleanly into this three-layer shape (e.g. a task
  that's pure open judgment with no real "hard constraints" to anchor it), the model may
  need a fourth case rather than being forced into this one.
- **Open question — now escalated, still not formally decided (updated 2026-09-07):**
  whether Confirmed/Typical/Recommended is a complete set of top-level tiers, or whether a
  fourth is needed for facts sourced from an instructor-provided reference standard — these
  are neither primary doctrine (Confirmed) nor a generic keyword guess (Typical), and forcing
  them into either mislabels their actual provenance.

  This was previously a one-instance question (Cut Sheet-derived data such as a confirmed
  ICV-per-platoon count that ATP 3-21.11 itself doesn't specify). It now has a **second,
  independent instance**: the exemplar-order corpus described in ADR-007. The instructor
  intends to grow the repository with reference orders (e.g. the Fayetteville order) that
  demonstrate what a *good* order looks like. Patterns learned from an exemplar order —
  structure, level of detail, completeness — are observed practice, not doctrine, and must
  never be cited as doctrinal authority.

  Two independent instances arriving from different directions means this is no longer
  hypothetical: the tier is needed, and it now has a workable definition —
  **exemplar-derived: observed in a verified reference document, not stated in doctrine.**
  A candidate name floated earlier but not adopted: "instructor reference standard."

  The remaining decision is naming and whether it sits as a fourth top-level tier or as a
  provenance qualifier on Confirmed. Until that is settled, do not silently file such facts
  under Confirmed or Typical. See ADR-007, which depends on this being resolved before an
  exemplar corpus is indexed.

---

## ADR-006: Blue Plan Consolidates Mission, Execution, Sustainment, and Command & Signal

**Status:** Accepted
**System:** Company OPORD Generator

### Context

A real OPORD has five paragraphs: Situation, Mission, Execution, Sustainment, and Command &
Signal. The pipeline's first three agents map cleanly to Situation (split across General
Situation and Threat Assessment, since Para 1 covers both the enemy and friendly/terrain
picture). The remaining four paragraphs — Mission, Execution, Sustainment, and Command &
Signal — needed a decision: one agent per paragraph (four more agents), or some consolidation.

### Decision

**One agent, Blue Plan, produces all four of Mission, Execution, Sustainment, and Command &
Signal**, rather than splitting them into separate agents. See `agent-design.md`'s Blue Plan
section for exactly which output belongs to which paragraph.

### Options considered

#### Option A — One agent per paragraph (Mission, Execution, Sustainment, Command & Signal each separate)

| | |
| --- | --- |
| **Pros** | Cleanest possible mapping to the doctrinal document structure; each agent has a narrow, single-paragraph responsibility |
| **Cons** | Splits apart content that is developed together in practice — a commander doesn't finalize a mission statement, then separately and later decide command relationships; four agents means four more sets of locked-input/output boundaries (ADR-002) to synchronize, for paragraphs that don't have the same kind of one-directional dependency chain Situation → Threat → Blue Plan does |

#### Option B — One consolidated Blue Plan agent *(chosen)*

| | |
| --- | --- |
| **Pros** | Matches how these four paragraphs are actually developed — in cohesion, not as independent problems each requiring its own upstream/downstream lock; one agent, one set of inputs (General Situation + Threat Assessment), one output to hand to Warning Order and Rubric Compliance |
| **Cons** | Blue Plan becomes the largest, most complex agent in the pipeline by a wide margin; a bug or ambiguity in one paragraph (e.g. Command & Signal) can't be isolated from the others as cleanly at the agent-boundary level |

### Rationale

Mission, Execution, Sustainment, and Command & Signal don't have the same kind of chained
dependency that justifies Situation → Threat → Blue Plan being separate agents (ADR-002) —
that split exists because each of those three genuinely cannot start until the one before it
is locked. Mission, Execution, Sustainment, and Command & Signal, by contrast, are facets of
a single commander's single decision: once the COA is chosen, the mission statement, the
scheme of maneuver, the sustainment plan, and the command relationships are all expressions
of that same decision, worked out together rather than sequentially. Splitting them into
separate locked agents would impose artificial synchronization overhead (ADR-002's
regenerate-from-here cost, paid four times over) on content that was never actually
sequential to begin with.

### Consequences

- Blue Plan's own internal structure (not agent-level, just organizational within its
  implementation) still needs to keep these four paragraphs' outputs clearly separated and
  labeled, the same discipline Task Organization applies to Confirmed vs. Typical — a reader
  of Blue Plan's output should be able to tell at a glance which paragraph a given line
  belongs to.
- Because Blue Plan is now the largest agent, its own internal test/spec structure will
  likely want the same slice-per-concern discipline Task Organization uses (see
  `bn_taskorg_generator/WORKFLOW.md`), scoped per paragraph rather than per agent.

### Revisit triggers

- If Sustainment or Command & Signal turns out to need its own upstream/downstream lock
  independent of the other three (e.g. if a future agent needs to consume just the
  sustainment plan without waiting on the full Blue Plan output), revisit toward splitting
  it out as its own agent.

---

## ADR-007: Three Planes — Retrieval for Doctrine, Deterministic Parsing for Ingestion, Library Composition for Graphics

**Status:** Accepted
**System:** Company OPORD Generator
**Date:** 2026-09-07

### Context

The doctrine foundation this system rests on is expected to grow enormously, and RAG
(Retrieval-Augmented Generation) was recommended externally as the way to implement the
system. Evaluating that recommendation surfaced a conflation worth naming: "the system needs
to handle more knowledge" and "the system needs to handle graphics" are different problems,
and RAG addresses only the first.

A real operations order is text *and* graphics, and the two complement each other — the
Tomahawk Strike order identifies its own task organization in a chart (Annex A, Exhibit 1),
while other orders state the same content in prose. Both must be supported.

Three findings from inspecting the real order (2026-09-06/07) constrain the design:

1. The order PDF is a vector export, fully text-extractable across all 54 pages. An earlier
   claim in the handoff docs that it had "no text equivalent anywhere" was never verified
   against the source and was false. Even the org chart's unit designations and echelon
   markers (`II` battalion, `I` company) are real text glyphs carrying x/y coordinates.
2. The order states grid coordinates in prose (29 grid-like references; e.g. `PU 9369` on the
   operational pages), so symbol placement need not be inferred from imagery.
3. The doctrine data most needed from the ATPs — unit org charts — lives in *figures*, which
   is precisely what naive RAG chunking handles worst.

The instructor also described how graphics are actually produced: a student takes the maps
**already included in the order**, uses them unaltered as a base, and applies their own
analysis to draw a scheme of maneuver on top using doctrinal symbols. Generation is, in the
instructor's words, "recreation" from a library rather than logic worked out from scratch.

### Decision

**Separate the system into three planes with different implementation strategies. Do not
apply one technique across all three.**

1. **Knowledge plane (doctrine) — retrieval.** RAG is the right tool here, and fits this
   project unusually well for a specific reason: retrieval returns source passages, which
   means it can cite. That is the same machinery this project's Confirmed/Typical/Recommended
   discipline already demands. Two constraints:
   - **Doctrine prose** (definitions, responsibilities, planning considerations) is retrieved.
     **Doctrine structure** (org charts, MTOE, unit composition) stays hand-curated and cited,
     as `unit_templates.py` already does. That file is a small, SME-verified, 100%-precision
     reference layer and must not be traded for a vector search that is approximately right.
   - **Retrieved doctrine is quoted verbatim with its citation, never paraphrased into the
     Confirmed tier.** A fluent but subtly wrong paraphrase in a tool that informs a
     certification decision is the worst available failure mode.
2. **Ingestion plane (the uploaded order) — deterministic parsing first.** Text extraction
   and coordinate-based reconstruction before any model-based reading. Vision models are a
   fallback for what geometry cannot recover, and their output is explicitly unconfirmed,
   never Confirmed.
3. **Generation plane — library composition.** Graphics are composed from a doctrinal symbol
   library (ADP 1-02 / MIL-STD-2525) and rendered programmatically. The provided base map is
   reused unaltered as a canvas; the system composites symbols over it.

**Explicitly rejected: generative image models for doctrinal graphics.** They produce output
that looks military and is wrong in the details, which disqualifies it for an artifact used
in a certification decision.

**Sequencing: RAG is not the next build.** Retrieval's value is proportional to corpus size,
and the doctrine corpus is not yet in the repository — the ATPs were deliberately excluded to
avoid bloat and their extracted data already lives in `unit_templates.py`. The prerequisite is
assembling and chunking that corpus with citation metadata. The ingestion plane is built
first, because it unblocks the actual daily workflow and develops the graphics understanding
the generation plane will need.

### Options considered

#### Option A — Adopt RAG as the system's primary architecture

| | |
| --- | --- |
| **Pros** | Single technique to learn and maintain; scales to a large doctrine corpus |
| **Cons** | Solves nothing in the graphics half; risks a vector store replacing verified structured templates with approximate retrieval; premature while the corpus doesn't exist yet |

#### Option B — Avoid RAG; keep all doctrine hand-curated

| | |
| --- | --- |
| **Pros** | Maximum precision; every fact SME-verified; no retrieval failure modes |
| **Cons** | Does not scale to the doctrine growth expected; hand-curation becomes the bottleneck on covering the long tail of unit types and planning considerations |

#### Option C — Three planes, technique matched to problem *(chosen)*

| | |
| --- | --- |
| **Pros** | Each subsystem uses the tool that actually fits; preserves verified structured doctrine while letting prose coverage scale; keeps graphics deterministic and citable |
| **Cons** | Three subsystems to build and reason about rather than one; the boundary between "doctrine prose" and "doctrine structure" needs judgment per source |

### Rationale

The planes fail differently, which is the core argument for separating them. Retrieval fails
by returning a plausible-but-wrong passage. Deterministic parsing fails loudly, by not
matching. Library composition fails by refusing to draw a symbol it does not have. Only the
first failure mode is silent, so only the first needs the verbatim-quotation guardrail — and
applying that guardrail everywhere would needlessly hobble the other two.

Reusing the provided base map unaltered also removes full map comprehension — the
research-grade computer-vision problem — from the critical path for generation. The human
supplies the terrain analysis, which is what the schoolhouse is certifying anyway.

### Consequences

- The doctrine corpus needs assembling with citation metadata before retrieval is worth
  building. That is now the gating task for the knowledge plane.
- Chunking must preserve figures and tables, or org-chart data will be silently shredded.
  This is a hard requirement, not a tuning detail.
- An exemplar-order corpus (reference orders showing what "good" looks like) is a **separate
  index from doctrine**, with different handling: exemplars supply patterns, never authority.
  Conflating the two is how a tool starts saying "per doctrine..." about one instructor's
  order. This depends on the citation-tier question in ADR-005's revisit triggers being
  resolved first.
- Symbol placement from stated grid coordinates requires georeferencing the extracted map
  image. **This experiment has now been run (2026-09-07) and the answer is yes.** The map
  pages' MGRS grid labels are real text glyphs in the margins — northings down the left edge,
  eastings along the bottom — and their spacing is linear, so a least-squares fit gives an
  invertible grid-to-page transform per page:

  | Map page | Scale | Mean residual | Worst-case error |
  | --- | --- | --- | --- |
  | 26 (city//zoomed in) | 84 pt per 1000m | 0.3–0.7 pt | 7–12 m |
  | 31 (wide area) | 23 pt per 1000m | 0.6–0.9 pt | 87–159 m |

  Northing and easting scales were fit independently and agree closely on both pages
  (page 26: −84.65 vs +83.89; page 31: −23.32 vs +23.34) — grid squares come out square,
  which a spurious fit would not produce.

  Critically, the error is well below the precision of the input: the order states 4-digit
  grids (e.g. `PU 9369`), which name a 1000m square. Transform error is therefore not the
  limiting factor in placement accuracy — the stated grid's own precision is.

  Three deterministic details any implementation must handle, all observed in this pass:
  1. **Footer text pollutes naive extraction.** Two-digit fragments from the classification
     banner sit in the same margin band as grid labels and must be excluded by position.
  2. **100km grid wraparound.** Labels run ...97, 98, 99, 00, 01... A naive numeric sort puts
     the 00–08 run before the 79–99 run and destroys the fit (observed: a 75km residual).
     Unwrapping the sequence fixes it completely.
  3. **Scale varies per page.** The transform must be fit per map page, never shared.

- The base map is a full-page raster image, so the system composites symbols *over* it and
  cannot restyle it. This matches the instructor's described workflow exactly: students reuse
  the provided map unaltered and draw their scheme of maneuver on top.

### Revisit triggers

- If the doctrine corpus stays small enough to remain hand-curated in full, the knowledge
  plane's retrieval half may never be needed — revisit before investing in indexing.
- ~~If the georeferencing experiment shows map gridlines are not recoverable as text, revisit
  the generation plane toward human-positioned symbol placement.~~ **Resolved 2026-09-07:**
  gridlines are recoverable as text and the transform fits to well within the input grids'
  own precision. Automated placement is viable; human-positioned placement is no longer the
  fallback the generation plane has to assume. Revisit only if a future order's maps turn out
  to be scans with no text layer, in which case placement falls back to manual for that order.
- If a vision model is ever measured as reliable on military symbology specifically (not on
  general imagery), revisit the ingestion plane's ordering — but require measurement on this
  domain, since general-purpose benchmarks do not transfer to echelon markers and branch
  icons.
