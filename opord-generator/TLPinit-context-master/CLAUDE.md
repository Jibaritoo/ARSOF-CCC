# Company OPORD Generator

The project is an AI assistant that generates a company-level operations order after a user
uploads a battalion operations order.

The assistant uses military doctrine and the uploaded battalion order as its source material.
The design includes specialized agents for task organization, general situation, threat
assessment, the friendly plan (blue plan/COA), warning order production, MTOE/schoolhouse
rubric compliance, and final assembly.

**Current status:** Task Organization is built and tested — see `bn_taskorg_generator/`
(sibling folder to this one). Every other agent is specified below but not yet implemented.

## Spec Bundle

Full specifications live in `resources/`. Load only what's relevant to the current task.

 ══ MODE A · LAZY — ACTIVE ══════════════════════════════════════════════

| Topic | File |
| --- | --- |
| **Current status, known bugs, missing files — START HERE for a fresh session** | `PROJECT_STATUS.md` |
| Goals & success metrics | `resources/constraints/goals.md` |
| Non-goals & constraints | `resources/constraints/non-goals.md` |
| User stories | `resources/requirements/user-stories.md` |
| Acceptance criteria | `resources/requirements/acceptance-criteria.md` |
| EARS requirements | `resources/requirements/ears.md` |
| Auth & permissions | `resources/requirements/auth.md` |
| Data model | `resources/requirements/data-model.md` |
| API contracts | `resources/requirements/api-contracts.md` |
| Agent architecture | `resources/architecture/agent-design.md` |
| Architecture decisions (ADRs) | `resources/architecture/adr.md` |
| Task Organization module (built) | `../bn_taskorg_generator/README.md` |

══ end MODE A ══════════════════════════════════════════════════════════════

<!-- ══ MODE B · EAGER — INACTIVE ══ -->

<!--
```
- Goals & success metrics → @resources/constraints/goals.md
- Non-goals & constraints → @resources/constraints/non-goals.md
- User stories → @resources/requirements/user-stories.md
- Acceptance criteria → @resources/requirements/acceptance-criteria.md
- EARS requirements → @resources/requirements/ears.md
- Auth & permissions → @resources/requirements/auth.md
- Data model → @resources/requirements/data-model.md
- API contracts → @resources/requirements/api-contracts.md
- Agent architecture → @resources/architecture/agent-design.md
- Architecture decisions (ADRs) → @resources/architecture/adr.md
```
-->

<!-- ══ end MODE B ══ -->

**Do not load the full `resources/` folder. Read only the file(s) relevant to the task at
hand. If unsure which file applies, ask before loading.**

<!--
════════════════════════════════════════════════════════════════════════════════
NOTES ON THIS FILE'S MECHANICS — HTML comments are stripped before this file enters
Claude's context, so nothing below costs tokens. Imports are NOT stripped. See warning.

CURRENT STATE: Mode A (lazy) is active. Only this file loads at launch (~900 tokens).

────────────────────────────────────────────────────────────────────────────────
WARNING — A COMMENT DOES NOT DISABLE AN IMPORT

An @path inside <!- - . . . - -> still imports. Import parsing runs before comment
stripping. The ONLY reliable way to neutralize an @ line is a fenced code block (```),
which import parsing skips by design.

Consequence: the two modes are not symmetric.
  · Mode A has no @ anywhere, so commenting it out is sufficient.
  · Mode B must be commented AND fenced, or it stays live while looking disabled.
────────────────────────────────────────────────────────────────────────────────

TO SWITCH TO MODE B (eager) — not recommended, but documented for completeness:

  1. Delete the "MODE A · LAZY — ACTIVE" opening marker and its "end MODE A" closing
     marker, so the table sits in the document body again.
  2. Un-fence Mode B's ten @ lines (remove the backtick fence) and uncomment the block.
  3. Restart Claude. Imports resolve only at launch; editing mid-session does nothing.

VERIFY WHICH MODE IS LIVE — from the project root:

  python3 -c "
  import re
  s=open('CLAUDE.md').read()
  s=re.sub(r'\`\`\`.*?\`\`\`','',s,flags=re.S)
  s=re.sub(r'\`[^\`]*\`','',s)
  print('EAGER' if '@resources/' in s else 'LAZY')
  "

  A plain grep for '@resources/' does NOT work — it matches the @ lines even when they
  are fenced and inert, and reports EAGER for a file that is actually lazy. The check
  above strips fenced blocks and code spans first, and deliberately does NOT strip
  comments, because a commented @ still imports.

  Or in a session, run /context and read the "Memory files" section:
    Mode A (lazy)  → CLAUDE.md alone, ~900 tokens, one entry
    Mode B (eager) → CLAUDE.md + all ten specs, ~20k tokens, eleven entries
════════════════════════════════════════════════════════════════════════════════
-->

### Routing guide

Match the request to the smallest sufficient file:

- Why we're building this, success metrics, who benefits → `goals.md`
- "Should we build X?" / scope questions / what's out of scope → `non-goals.md`
- Who needs what, and why they need it → `user-stories.md`
- What "done" means, Given/When/Then, test targets → `acceptance-criteria.md`
- Formal "shall" requirements, precise triggers and responses → `ears.md`
- Who can see or do what (currently: nobody, no auth exists yet) → `auth.md`
- Field names, types, relationships for Task Organization's data → `data-model.md`
- API endpoints (none exist yet — CLI only) → `api-contracts.md`
- The 7-agent pipeline, dependencies, human-in-the-loop gates → `agent-design.md`
- Why we chose X over Y, settled decisions, revisit triggers → `adr.md` — ADR-001 is the
  instructor's reference example (a different system); real decisions start at ADR-002
- How Task Organization actually works, in detail → `../bn_taskorg_generator/README.md`
  and its own `specs/SLICE_1A.md` through `SLICE_1L.md`

Cross-cutting questions may need two files. Two is a judgment call; nine is a mistake.

The requirements files layer, from loosest to tightest: `goals.md` (why) → `user-stories.md`
(who and what) → `acceptance-criteria.md` (how we'll know) → `ears.md` (exact obligations).
For "what should this do?", start at the layer that matches the question's precision.

## Working agreements

- **Cite what you read.** When an answer comes from a spec or a doctrine source, name it.
  If you answered without opening one, say so — that distinction is the point of this
  repository.
- **Prefer the spec over inference.** If the spec is silent, say it's silent. Do not invent
  a field, endpoint, agent behavior, or doctrine fact and present it as specified.
- **Flag contradictions.** Specs and doctrine sources may conflict. Surface the conflict; do
  not silently pick a side.
- **Confirmed vs. typical, always separate.** A fact stated in the BN order or a cited
  doctrine paragraph is confirmed. A common-knowledge guess by unit type is typical/
  unconfirmed. These never merge — see `agent-design.md` and `data-model.md`.
- **Unclassified sources only.** Every doctrine source used must be unclassified and
  publicly releasable. Verify before use; do not process anything else.
- **No unit-type assumptions.** Only unit types with an actual cited doctrine template are
  treated as "confirmed" structure — see `non-goals.md` for which types aren't modeled yet.
