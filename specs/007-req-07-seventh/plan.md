# Implementation Plan: Triggers & Bindings — Timer Trigger + Queue/Blob Storage

**Branch**: `REQ-07-triggers-bindings` | **Date**: 2026-08-22 | **Spec**: specs/007-req-07-seventh/spec.md

**Input**: Feature specification from `/specs/007-req-07-seventh/spec.md`

## Summary

Add a blob storage output binding to the existing timer trigger in `function_app.py`, so the timer fires every 5 minutes and writes both a queue message to the `outgoing` queue and a blob to an Azurite-local container. The queue trigger already present must continue to function reading from the `outgoing` queue using the `AzureWebJobsStorage` connection string from `local.settings.json`. All storage access uses the Azurite emulator locally (`UseDevelopmentStorage=true`). The feature depends on REQ-03 (configuration & settings) for the connection string pattern.

## Technical Context

**Language/Version**: Python 3.11 (pinned via `.python-version`; 3.11.16 on this machine)

**Primary Dependencies**: `azure-functions==1.25.0` (runtime, unchanged); `ruff==0.16.4` (dev gate, unchanged). No new dependencies — stdlib `os` only for reading settings.

**Storage**: Azurite emulator local (`azurite -s`). `AzureWebJobsStorage: UseDevelopmentStorage=true` in `local.settings.json.example` maps the connection string read at runtime.

**Testing**: Manual smoke verification with real `func start` runs recorded in
`specs/007-req-07-seventh/verification-log.md`. Lint/format gate: `ruff check . && ruff format --check .`.

**Target Platform**: Local Azure Functions host via Core Tools on macOS/Linux shell with Azurite emulator; no live Azure resources created this chapter.

**Project Type**: Tutorial / single Azure Function App (v2 Python programming model, single entry-point file). Handlers remain in `function_app.py` per constitution V — no `functions/`/`shared/` extraction until a second helper truly exists.

**Constraints**: 
- Real `local.settings.json` stays gitignored; only the example twin with placeholders is committed (constitution IV).
- Azurite emulator preferred per constitution IV over live Azure resources.
- Every non-obterm defined in plain language (beginner audience).
- All documented bindings exercised with real requests during development; results recorded in verification log (FR-007, SC-005).
- `local.settings.json.example` MUST be updated with any new connection strings/placeholders (FR-005, FR-007, SC-007).

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Evidence |
|-----------|--------|----------|
| I. Learning-First, Working Software | ✅ Pass | Timer trigger + queue binding already function; blob binding added minimally; chapter will document observed behavior only |
| II. Reproducible Environments | ✅ Pass | No toolchain changes: pinned Python, pinned deps, venv setup already documented in README |
| III. Verify Before Done | ✅ Pass | quickstart.md defines executable verification; verification-log.md records real requests; Azurite smoke gate applies |
| IV. Secrets & Cloud Safety | ✅ Pass | Real settings file stays gitignored; example twin gains only placeholder values; no cloud resources created |
| V. Simplicity With Documented Intent | ✅ Pass | Single minimal change to `function_app.py` (one additional output binding); no new directories/abstractions; teaching purpose justified |

Post-design re-check: no violations introduced. The design adds one blob output binding alongside the existing queue output binding; complexity tracking table stays empty.

## Project Structure

### Documentation (this feature)

```text
specs/007-req-07-seventh/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output: decisions + probe evidence
├── data-model.md        # Phase 1 output: binding entities + artifact rules
├── contracts/
│   └── function-bindings.md  # Phase 1 output: timer trigger contract + queue contract
├── quickstart.md        # Phase 1 output: validation scenarios 1–6
├── verification-log.md  # Created during implementation (SC-003 evidence; NOT a plan artifact)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

Single-project layout, unchanged in shape per AGENTS.md "actual" layout — handlers remain in the entry-point file:

```text
function_app.py                 # modified: + func.Out[func.Blob(...)] to timer trigger
local.settings.json.example     # modified: + BlobStorage connection placeholder
local.settings.json             # UNTRACKED (gitignored): reader's real copy; never committed
docs/
├── 01-scaffold-project.md      # untouched
├── 02-entry-point.md           # untouched
├── 03-configuration-settings.md # untouched
├── 04-testing-debugging.md      # untouched
├── 05-config-req06.md           # untouched
├── 06-req-06-third.md           # untouched
└── 07-triggers-bindings.md      # NEW: the chapter
README.md                       # modified: chapter-07 row + smoke-check instructions
tests/                          # stays empty this feature
requirements.txt               # untouched (azure-functions==1.25.0)
requirements-dev.txt           # untouched (ruff==0.16.4)
.python-version                # untouched (3.11.16)
host.json                      # untouched
AGENTS.md                      # untouched
```

**Structure Decision**: Keep everything in the existing single-project tutorial layout. The feature touches exactly seven tracked paths (four deliverables plus spec artifacts); introducing source directories would violate constitution V for zero teaching benefit at one handler.

## Implementation Phases

Discrete, ordered phases. Each phase ends verifiable; FR/SC references in brackets. Phases are ordered so the chapter can only describe behavior that has already been proven live (FR-002).

### Phase 1 — Add blob output binding to timer trigger (code first)

1. Edit `function_app.py`: add `func.Out[func.Blob("samples-workitems/{rand-guid}")]` as a second output binding on the `TimerExample` function, alongside the existing `func.Out[func.Queue("outgoing")]`. The blob path `{rand-guid}` generates a unique name per firing; append the schedule timestamp to the name per FR-003. [FR-003, FR-002]
2. Verify `import os` is already present (it is, line 3 of `function_app.py`); no new imports needed. [FR-002]
3. Run `ruff check . && ruff format --check .` — both must pass. [FR-007]
4. Local smoke: copy `local.settings.json.example` → `local.settings.json`, start host with Azurite (`azurite -s` then `func start`), invoke timer manually or wait for first firing, verify no startup errors. [FR-002, FR-005]

### Phase 2 — Prove the behavior live and log it

1. Start Azurite emulator: `azurite -s` in background.
2. Start the Functions host: `func start`.
3. Wait for the timer to fire (or press `Ctrl+C` then `func start` to trigger once if using a shorter interval for testing).
4. Verify in host logs: "Timer trigger function ran" + "Queue message set" + "Blob upload" lines.
5. Verify in Azurite: queue `outgoing` has a new message via `az storage queue message list`.
6. Verify in Azurite: blob container `samples-workitems` has a new blob with name containing the timestamp.
7. Record every request + observed state in `specs/007-req-07-seventh/verification-log.md`. [FR-003, US1, SC-001, SC-002, SC-003]
8. Stop Azurite and host; clean shutdown verified.

### Phase 3 — Update `local.settings.json.example` with blob placeholder

1. Add a placeholder key for the Azurite connection if needed (the existing `AzureWebJobsStorage: UseDevelopmentStorage=true` covers both queue and blob since they share the same storage account emulation).
2. Ensure the example twin documents any new keys readers need to know about. [FR-005, FR-007, SC-007]

### Phase 4 — Write the chapter document `docs/07-triggers-bindings.md`

Write the beginner chapter grounded strictly in Phase 1–2 observations:

1. Concepts defined at/before first use: timer trigger, queue output binding, blob output binding, Azurite emulator, `UseDevelopmentStorage=true`, `AzureWebJobsStorage` connection string, `{rand-guid}` naming pattern.
2. Mechanism walkthrough: timer fires → `func.Queue("outgoing").set()` executes → message appears on queue → `func.Blob("samples-workitems/{rand-guid}").set()` executes → blob appears in container. Explain how the single timer function has two output bindings.
3. Cloud mapping paragraph: same bindings exist in Azure (Azure Queue + Azure Blob); Azurite mimics them locally; no resources created this chapter (explained conceptually per spec assumption).
4. Connection strings: definition, how `UseDevelopmentStorage=true` maps to `AzureWebJobsStorage`, why the emulator is preferred per constitution IV.
5. Edge cases as observed: Azurite not running → host error message; queue name auto-created on first write; blob container auto-created on first write; invalid blob name → startup error.
6. Self-check exercise + answer key solvable from the chapter alone (FR-006); key must match live behavior (SC-005).
7. Every python excerpt must be copied from the committed `function_app.py`, never retyped. [FR-001, FR-002, FR-005, FR-006, FR-007, FR-010, US1–US4]

### Phase 5 — Keep the README accurate

1. Add chapter-07 row to the README's "What this teaches (so far)" table.
2. Extend the run/smoke-check section with Azurite startup + `func start` instructions specific to this chapter.
3. Touch nothing else. [FR-008]

### Phase 6 — Final verification gate (definition of done)

Execute all quickstart scenarios 1–6 for real:

1. Clean-checkout simulation: zero manual edits, fresh Azurite + host start (Scenario 1).
2. Timer fires → queue message + blob created (Scenario 2).
3. Verify Azurite queue + blob state via CLI (Scenario 3).
4. Excerpt fidelity diff: chapter python blocks vs `function_app.py` (Scenario 4).
5. Self-check answer key vs live behavior (Scenario 5).
6. `ruff check . && ruff format --check .` (Scenario 6).
7. Secrets scan over tracked files (Scenario 7, SC-002).
8. Write `specs/007-req-07-seventh/verification-log.md` documenting every executed request and observation (SC-005).

All gates green = done. [SC-001..SC-007]

## Complexity Tracking

> Fill ONLY if Constitution Check has violations that must be justified.

None — all five principles pass pre- and post-design; no deviations to justify.