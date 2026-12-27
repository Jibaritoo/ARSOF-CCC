# Development Workflow — Spec-First TDD

Every slice in this project follows the same four-step loop. Don't
write implementation code outside of this loop — if you're about to
write a function and there's no failing test for it yet, stop and
write the test first.

## The loop

### 1. Spec
Before any code, write the spec in `specs/SLICE_<id>.md` with these
four sections:
- **Name / Scope** — what this slice does, in one sentence.
- **Acceptance Criteria** — the conditions that must be true for this
  slice to be "done." These should be checkable facts, not vague goals.
- **Test Targets** — the specific things a test must verify. This is
  the bridge between acceptance criteria (human-readable) and actual
  test code (machine-checkable). If you can't turn a test target into
  an `assert` statement, it's not concrete enough yet.
- **Dependencies** — which other slices must exist first.

### 2. Red — write the test, watch it fail
Translate each Test Target into a `pytest` test in `tests/`. Run it:

```bash
pytest tests/test_<slice>.py -v
```

It should fail — either with an assertion error (if a stub exists) or
an import/attribute error (if nothing exists yet). **This failure is
the point.** It proves the test is actually checking something, and
gives you a concrete, unambiguous definition of "not done yet."

### 3. Green — implement, watch it pass
Write the minimum code needed to make the test pass. Nothing extra.
Run the same command again:

```bash
pytest tests/test_<slice>.py -v
```

All tests pass → the slice satisfies its own acceptance criteria by
construction, because the tests *are* the acceptance criteria made
executable.

### 4. Refactor
With a green safety net, clean up naming, remove duplication, etc.
Run the full suite after any refactor to confirm nothing broke:

```bash
pytest -v
```

## Why this order matters

Writing the test first forces the acceptance criteria to be concrete
*before* you commit to an implementation. It's easy to write vague
acceptance criteria like "attached units are identified" — but you
can't write `assert ...` against something vague. Being forced to
write the assertion first catches ambiguity while it's still cheap to
fix, instead of after you've built something that half-solves an
under-specified problem.

## Current project status

Run this to see where things stand:

```bash
pip install -r requirements.txt
pytest -v
```

Every slice currently in `specs/` has a corresponding test file and
passing implementation. When Slice 1J's "doctrinally sound" acceptance
criterion gets tightened (see `specs/SLICE_1J.md` → Open Items), that's
a new Red step: write the tighter test first, watch it fail against
the current placeholder table, then update the implementation.

## Adding the next slice

1. Copy the pattern in any `specs/SLICE_*.md` file.
2. Fill in Name/Scope, Acceptance Criteria, Test Targets, Dependencies.
3. Write the test file in `tests/` from the Test Targets. Run it, confirm it fails.
4. Implement in the matching `taskorg/` module. Run again, confirm it passes.
5. Update the spec file's Status to "Implemented."
