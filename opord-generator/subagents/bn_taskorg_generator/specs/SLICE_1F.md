# Slice 1F — Annex / Appendix Ingestion

**Status:** Unblocked 2026-09-06 — the open question is answered; implementation not started

## Name / Scope
Real BN orders sometimes place direct support (and possibly other)
relationships in annexes/appendices rather than paragraph 1 (Task
Organization). The current extractor only reads whatever text it's
handed, on the assumption it's the Task Organization paragraph. This
slice is about getting annex/appendix content into the system at all.

## Open Question — ANSWERED 2026-09-06 by evidence from the real order
How should annex/appendix content get into the system?
Options raised were:
- User supplies annex text as a second input file alongside the base order.
- Treat the whole OPORD as one blob and scan all of it, not just para 1.

**The second. The order answers this itself.** Paragraph 1 of the real
Tomahawk Strike order says only *"(U)Task Organization: Refer to Annex A
(Task Organization)"*, and Civil Considerations says only *"Refer to Tab
C"*. A tool that reads paragraph 1 alone reads cross-references, not
content. Asking the user to supply annexes separately would also be
asking them to do the work of finding what the order already contains.

Slices 2 through 5 are built this way already: every agent receives the
whole document as `{page number: text}` and extracts from wherever the
content actually lives, citing the page. Agents routinely pull from
pages 6 through 17 of a 54-page order.

**Remaining work for this slice** is narrower than originally framed:
not "get annex content into the system" — that is solved — but follow a
cross-reference when a paragraph answers with one. Both General
Situation and Blue Plan already *detect* and warn about reference-only
paragraphs; neither yet resolves the pointer to the annex it names.

## Dependencies
Slices 1A, 1E, 1D (whatever ends up needing annex-sourced data).
