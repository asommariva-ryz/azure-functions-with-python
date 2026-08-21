# Implementation Plan: Scaffold the Azure Functions Python Project

**Branch**: `REQ-01-scaffold-project` | **Date**: 2026-08-21 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-scaffold-project/spec.md`

## Summary

Scaffold the tutorial's Azure Functions project using the official Azure
Functions Core Tools CLI (`func init` + `func new`), producing a Python v2
programming-model Function App (`function_app.py` entry point with decorators)
whose single template HTTP function runs locally via `func start` and answers
an HTTP GET with its greeting. The scaffold is made reproducible (pinned
Python 3.11.16, pinned dependencies), secret-safe (`local.settings.json`
ignored, committed example twin), and teachable (README skeleton plus chapter
`docs/01-scaffold-project.md` explaining every command and generated file for
absolute beginners).

## Technical Context

**Language/Version**: Python 3.11, pinned to 3.11.16 via `.python-version`
(verified on this machine: `/opt/homebrew/bin/python3.11` = 3.11.16; note the
system `python3` on PATH is macOS's 3.9.6 — see research.md quirk Q1)

**Primary Dependencies**: Azure Functions Core Tools `func` 4.13.0 (scaffolding
+ local host); `azure-functions==1.25.0` (Python worker library, pinned);
`ruff==0.16.4` (lint/format, dev-only — the tooling AGENTS.md designates)

**Storage**: N/A for this feature. The generated `local.settings.json` sets
`AzureWebJobsStorage=UseDevelopmentStorage=true` (Azurite emulator string).
Empirically verified: an HTTP-only app starts and serves without Azurite
running. Azurite becomes relevant in later storage chapters.

**Testing**: This feature has no unit-testable logic (template code only).
Verification is the documented manual smoke gate defined in
[quickstart.md](./quickstart.md) (clean setup → `func start` → HTTP GET →
200 + greeting), per constitution III ("documented manual smoke checks
otherwise"). `pytest` arrives with the first behavior-bearing requirement.

**Target Platform**: Local development machine (macOS/Linux shells; Windows
users adapt shell commands — noted in README prerequisites). No cloud
deployment in this feature.

**Project Type**: Single Azure Functions project (serverless web-service
scaffold) + tutorial documentation.

**Performance Goals**: None (tutorial scaffold). Host ready-to-serve observed
in ~4 s locally.

**Constraints**: Beginner audience — every command and file explained in plain
language; every documented command must have been actually executed during
development (SC-003); no secrets or machine-specific values tracked (SC-002).

**Scale/Scope**: One Function App, one HTTP-triggered function (`HttpExample`),
~10 tracked files at end of this feature.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Evidence |
|-----------|--------|----------|
| I. Learning-First, Working Software | ✅ PASS | Deliverables include a working locally-running function and a chapter that explains every artifact; verification gate proves end-to-end execution before "done". |
| II. Reproducible Environments | ✅ PASS | `.python-version` pins 3.11.16; `requirements.txt` pins exact versions; README documents exact setup commands; no portal-created resources exist. |
| III. Verify Before Done | ✅ PASS | quickstart.md defines executable smoke checks (clean setup → curl → expected 200/greeting). Automated tests deferred with justification: zero project logic at this stage; constitution permits documented manual smoke checks. |
| IV. Secrets & Cloud Safety | ✅ PASS | `local.settings.json` gitignored (root `.gitignore` already covers it); `local.settings.json.example` committed with placeholders; storage setting points at the local emulator; no live Azure resources created. |
| V. Simplicity With Documented Intent | ✅ PASS | Only official scaffolding output + two docs + one dev tool (`ruff`, justified: AGENTS.md names it as the configured lint gate). No frameworks or abstractions introduced. |

**Post-design re-check (after Phase 1)**: re-evaluated — all five principles
still PASS. The only additions beyond raw scaffold output are the pinned
versions, the example settings twin, ruff as dev dependency, and the two
documents; each maps directly to a functional requirement (FR-002/003/005/006/
007/008). No violations to record in Complexity Tracking.

## Project Structure

### Documentation (this feature)

```text
specs/001-scaffold-project/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/
│   └── http-endpoint.md # Phase 1 output: local HTTP contract of HttpExample
├── checklists/          # Pre-existing (spec quality checklist)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
function_app.py              # Entry point: app = func.FunctionApp() + decorated HttpExample handler (v2 model)
host.json                    # Functions host config (v2.0 schema, extension bundle [4.*, 5.0.0))
local.settings.json          # Local settings — GITIGNORED, created by func init
local.settings.json.example  # Committed placeholder twin of local.settings.json
requirements.txt             # Pinned runtime deps: azure-functions==1.25.0
requirements-dev.txt         # Pinned dev deps: ruff==0.16.4
.python-version              # Pins 3.11.16
.gitignore                   # Curated root ignore (pre-existing; verified func init does not overwrite it)
.vscode/extensions.json      # Editor recommendation emitted by func init (committed)
README.md                    # Tutorial entry point: what/prerequisites/setup/run/cleanup-note
docs/
└── 01-scaffold-project.md   # Chapter 1: explains every command and every tracked file
AGENTS.md                    # Updated so recorded layout matches actual v2 scaffold (FR-008)
tests/                       # Empty at this stage; pytest arrives with first testable logic
```

Note: the v2 programming model does **not** create a `functions/` directory —
`func new` appends the decorated handler into `function_app.py`. Later
requirements may introduce `functions/` and `shared/` modules (per AGENTS.md
target layout) once there is more than one handler; AGENTS.md is updated in
Phase 5 to describe the *actual* current structure while keeping the future
target visible.

**Structure Decision**: Single-project layout at repository root (no `src/`),
matching AGENTS.md's target layout and the constitution's "one directory per
tutorial/project, self-contained" rule.

## Implementation Phases

Discrete, ordered phases. Each phase ends verifiable; FR references in brackets.

### Phase 1 — Scaffold with official tooling
Run `func init . --python --worker-runtime python` at repo root. Confirm the
generated v2-model artifacts exist exactly as researched (`function_app.py`,
`host.json`, `requirements.txt`, `local.settings.json`,
`.vscode/extensions.json`). Keep the pre-existing curated root `.gitignore`
(verified: `func init` does not overwrite an existing `.gitignore`); append
`.python_packages/` to it. [FR-001]

### Phase 2 — Create the template HTTP function
Run `func new --name HttpExample --template "HTTP trigger" --language python
--authlevel anonymous`. Verified behavior: appends the decorated handler into
`function_app.py` (route `HttpExample`). Record the programming model facts
(entry-point file, decorator style, route) in the chapter and AGENTS.md. [FR-001,
FR-004, FR-009]

### Phase 3 — Pin runtime and dependencies
Commit `.python-version` containing `3.11.16`. Pin `azure-functions==1.25.0`
in `requirements.txt`. Add `requirements-dev.txt` pinning `ruff==0.16.4`
(install with `pip install -r requirements-dev.txt`; justified under
constitution III/V as the AGENTS.md-configured lint gate). No pytest yet —
deferred with written rationale (see Technical Context / research.md D7). [FR-002,
FR-003]

### Phase 4 — Secrets hygiene
Create `local.settings.json.example` mirroring the generated
`local.settings.json` structure with placeholder-safe values. Verify
`git status` shows `local.settings.json` as ignored and the example as
trackable. [FR-005, SC-002]

### Phase 5 — Documentation
Write `README.md` skeleton (what the tutorial teaches, prerequisites incl.
Windows note, setup/run commands, statement that cloud deployment comes later,
cleanup placeholder pointing to future chapters). Write
`docs/01-scaffold-project.md` explaining every executed command and every
tracked file in beginner language, including the three edge cases from the
spec (port already in use, wrong Python version, global-vs-venv installs) and
the harmless "Python 3.9 EOL" log warning (research.md Q1). Update AGENTS.md
project-layout section to match the actual scaffold. [FR-006, FR-007, FR-008]

### Phase 6 — Verification gate (definition of done)
Execute quickstart.md end-to-end from a clean copy of tracked files:
venv creation → `pip install -r requirements.txt` → `func start` →
`curl http://localhost:7071/api/HttpExample?name=<name>` returns 200 with
greeting (and the no-name variant returns 200 with the pass-a-name message) →
`ruff check . && ruff format --check .` passes → tracked-file scan shows no
secrets/machine-specific values. All documented commands must have been run
for real during this phase (SC-003). [FR-004, SC-001..SC-004]

## Complexity Tracking

> No constitution violations — table intentionally empty.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| (none)    |            |                                     |
