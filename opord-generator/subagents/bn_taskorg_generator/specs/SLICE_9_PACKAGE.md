# Slice 9 — Remaining graphics and the test package

**Status:** Implemented as drafts

## Name / Scope
From one battalion order and a company, write every product the tool can
draft: the order (Markdown and Word), WARNO, rubric check, task
organization and all seven required graphics, plus a local web page to
run it.

## Rules
- Every graphic is a DRAFT and is never counted by the rubric as done.
- Platoon tasks and the form of maneuver are not in the battalion order.
  They are proposed (frontal attack: main effort assaults, supporting
  efforts support by fire and suppress) and labelled as proposals.
- A position is drawn on a map only from a grid the order states. With no
  readable map page, stated grids are plotted relative to each other and
  the slide says there is no map.
- A product that cannot be drawn says why. It is not filled with guesses.
- The web page listens on this computer only (127.0.0.1).

## Test Targets
- The friendly plan passes `CoaPlan.check()`, has one main effort, four
  phases, decisive phase 3, and a note that the tasks are proposed.
- No friendly plan when the order gives the company no tactical task.
- A package from a fictional order holds all seven graphics and a .docx.
- A missing enemy COA skips the threat products and says why.
- The web page turns an uploaded order into a zip.
