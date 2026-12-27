# API Contracts

## Current state: no API

There is no HTTP API in this project today. The only interface is the Task Organization
module's command-line tool — see `bn_taskorg_generator/README.md` for the actual commands
(`ingest`, `validate`, `generate-text`, `generate-pptx`, `run`).

This file is a placeholder for if this becomes a hosted application. Nothing below is
designed yet, and nothing should be assumed from this file until it has real content.

## If/when an API is designed

An API only becomes necessary if this moves to a hosted, multi-user context — see `auth.md`'s
open question on deployment model. At that point this file should define endpoints the same
way the CLI commands do today, at minimum one per pipeline stage: ingest, task-org,
situation, threat, blue-plan, warno, rubric-check, and final assembly. The exact shape
should follow from real usage, not be speculated here.

## Not in this version

Everything. There is no API surface to document yet.
