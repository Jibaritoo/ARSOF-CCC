# Slice 1L — Guided Interactive Intake

**Status:** Implemented

## Name / Scope
A single guided command that walks a user from "I have an OPORD file"
to "here is my company's task organization," without requiring them to
know any CLI flags, file paths, or doctrine template names. Replaces
the need to memorize `run`'s argument order: the user is told where to
put the order, then *chooses* from options the tool derives from the
order itself rather than typing free text that has to match exactly.

This is a UX wrapper only. It adds no new extraction, doctrine, or
assembly logic — it calls the same functions `run` does (Slices 1A/1B/
1C/1D/1E for ingestion and validation, 1G/1H for reference data, 1I/1J
for rendering, 1K for scoping). Anything it can't do is a limitation of
those slices, not of this one.

## Name / Scope — the intake folder
The tool owns a designated upload folder and prints its absolute path,
so "where do I put the file" has one answer the user can copy. The
folder is created if missing and is git-ignored: real orders are
training material and must not be committed.

## Acceptance Criteria
- The command prints the absolute path of the upload folder, so the
  user knows exactly where to drop the file.
- If the folder is empty, the user is told, given the path, and offered
  a chance to add a file and continue — not dropped straight out with
  an error.
- If exactly one usable order file is present, it is used and named
  back to the user (no pointless menu of one).
- If several are present, the user picks from a **numbered list**.
- PDFs are accepted (Slice 1A), since that is the format real orders
  arrive in. Unsupported file types are rejected **by name**, never
  silently skipped or half-parsed — the "never silently drop" principle
  applied at the intake boundary.
- **A readable order that yields no parseable task organization is
  explained, not reported as an empty result.** This is the realistic
  PDF outcome today: the text extracts fine, but a real order states
  its task organization in Annex A, often as an org chart whose text
  arrives as spatially-positioned fragments rather than the headed
  `Organic:` / `Attached:` blocks the extractor parses. The message must
  say so and point at the transcription workflow.
- The list of companies offered is **derived from the uploaded order**,
  not hardcoded or supplied by the user, and is presented as a numbered
  choice so the user cannot mistype a designation.
- If the order yields no organic companies, the user is told the order
  parsed but no companies were found — not shown an empty menu.
- The doctrine template is also chosen from a numbered list, with the
  default marked. Skipping this prompt would silently apply the IBCT
  rifle-company template to, e.g., a Stryker company, producing
  doctrinally wrong structure — the same class of error Slice 1G's HHC
  auto-routing exists to prevent.
- Validation flags (Slices 1A–1E) and attribution warnings (Slice 1K)
  are surfaced before the files are written, not buried after.
- Output is written to a stated directory and every path is echoed.

### Full order from the menu (added 2026-12-27)
- `start` writes the company order, the warning order and the rubric
  check as well as the task organization, by calling the Slice 7
  orchestrator. It adds no generation logic of its own.
- When the chosen order has no parseable task organization, the user is
  offered any other file in the upload folder that does have one (the
  transcription workflow), or may skip.
- Skipping still produces the order. Companies are then read from the
  order's Tasks to Subordinate Units, the task organization section is
  left as commander input, and the output says so. No task organization
  files are written, and ones left by an earlier run are called out.
- An order with neither a task organization nor addressed companies is
  still refused with the Annex A explanation.
- PDF pages stay separate, so citations name the real page.
- The rubric summary is presence only, never a score.
- The threat COA sketch (Slice 8) is written when the order supports one,
  with what is still missing. When it does not, the reason is stated.

## Test Targets
- With one `.txt` order in the upload folder, the flow selects it
  automatically and names it in the output.
- The companies offered in the menu come from the parsed order
  (a two-company order offers exactly those two).
- Choosing option "2" generates the task org for the *second* listed
  company, confirming selection is by index, not by typed name.
- A `.pdf` in the upload folder produces a clear, specific rejection
  mentioning both plain-text-only and the graphic org chart limitation.
- An empty upload folder prints the folder's absolute path and does not
  traceback.
- An order with no organic companies gives a clear "no companies found"
  message rather than an empty prompt.
- Attribution warnings from Slice 1K (e.g. a battalion-attributed
  support asset) appear in the command's output.
- The generated markdown file exists at the reported path.
- `start` writes the order, WARNO and rubric files.
- A task organization in a second file is offered and used.
- Skipping it still yields an order, with the gap stated.

## Dependencies
Slices 1A/1E (load + extract), 1B/1C/1D (unit identification),
1G (doctrine templates), 1H (capabilities), 1I/1J (rendering),
1K (scoping and attribution warnings).

## Known limitation inherited from Slice 1A
`ingestion/loader.py` reads plain text only. Until that TODO is
resolved *and* the graphics-reading capability exists (see
`agent-design.md`, "Graphics — three distinct capabilities," where
reading graphics is capability #1 and explicitly experimental), a real
OPORD PDF cannot be ingested end-to-end. The transcription workflow
used for the Tomahawk Strike stress test remains the way to handle a
graphic-only Task Organization: a human transcribes the org chart into
text, clearly labeled as a transcription.

## Implementation
`taskorg/cli.py` — `start` command and its `_choose` / `_select_order_file`
helpers.

## Tests
`tests/test_cli.py`
