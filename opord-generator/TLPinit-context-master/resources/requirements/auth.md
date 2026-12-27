# Auth & Permissions

## Current state: none

This system currently has no authentication or authorization layer. It runs as a local CLI
tool operated by one person at a time — see `bn_taskorg_generator/README.md` for the actual
interface. There are no roles, no login, and no permission checks anywhere in the codebase
today.

This is a real gap, not an oversight glossed over: if this ever becomes a hosted, multi-user
application, an auth model needs to be designed *before* that happens, not bolted on after.
This file is the placeholder for that design when it's needed.

## Anticipated roles (not implemented)

Based on `user-stories.md`, at minimum:
- **Student/Commander** — produces and reviews their own draft.
- **Instructor** — views/grades a student's draft against a rubric; should not need write
  access to someone else's in-progress draft.

Whether these need real enforcement depends entirely on whether this becomes a shared,
hosted tool (multiple students' drafts living in one system) versus staying a local,
single-user tool (each student runs their own copy). That decision hasn't been made.

## Open questions

- Single-user local tool vs. hosted multi-user app — undecided, and this decision drives
  almost everything else in this file.
- If hosted: does an instructor need read access to in-progress drafts, or only completed
  ones?
- If hosted: what happens to a draft after a course ends — retention, deletion?

None of the above should be guessed at. Revisit when the deployment model is decided.
