# Implementation Plan: Configuration & Settings

**Branch**: `REQ-03-configuration-settings` | **Date**: 2026-08-21 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/003-configuration-settings/spec.md`

## Summary

Teach configuration management to absolute beginners: readers learn that
`local.settings.json` "Values" are handed to their code as environment
variables, change app behavior by editing configuration only, and keep secrets
out of git via the committed-example-twin pattern. The technical approach is a
single minimal teaching handler (`ConfiguredGreeting`) that reads the named
setting `GreetingWord` via `os.environ.get("GreetingWord", "Hello")` at request
time — no new dependencies — plus one new chapter (`docs/03-configuration.md`)
documenting only empirically observed behavior, and minimal README/contract
updates. Every mechanism claim in the chapter was verified live against Core
Tools 4.13.0 during planning (research.md), including two findings that refine
the spec's assumptions: empty-string values behave like absent settings (the
host does not inject them), and locally a real shell environment variable
overrides the file's value.

## Technical Context

**Language/Version**: Python 3.11 (pinned via `.python-version`; 3.11.16 on this machine)

**Primary Dependencies**: `azure-functions==1.25.0` (runtime, unchanged); `ruff==0.16.4` (dev gate, unchanged). No new dependencies — stdlib `os` only.

**Storage**: N/A — HTTP-only app. `AzureWebJobsStorage: UseDevelopmentStorage=true` exists in settings but no handler touches storage; Azurite not required.

**Testing**: Manual smoke verification with real HTTP requests recorded in `specs/003-configuration-settings/verification-log.md` (rationale for no pytest yet: research.md D11). Lint/format gate: `ruff check . && ruff format --check .`.

**Target Platform**: Local Azure Functions host via Core Tools 4.13.0 on macOS/Linux shell; cloud deployment is explained conceptually only this chapter.

**Project Type**: Tutorial / single Azure Function App (v2 Python programming model, single entry-point file)

**Performance Goals**: N/A (tutorial; no latency or throughput requirements)

**Constraints**: Existing `HttpExample` + `Greet` responses MUST stay byte-identical (FR-003, REQ-02 contract); secrets never committed (constitution IV); every non-obvious term defined in plain language (beginner audience); chapter documents only demonstrably running behavior (FR-001).

**Scale/Scope**: 3 functions total (+1); 1 new chapter document; example twin +1 key; README +2 edits.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Evidence |
|-----------|--------|----------|
| I. Learning-First, Working Software | ✅ Pass | Handler runs end-to-end (verified in planning probes); chapter documents observed behavior only; code favors clarity (one `os.environ.get` call) |
| II. Reproducible Environments | ✅ Pass | No toolchain changes: pinned Python, pinned deps, venv setup already documented in README |
| III. Verify Before Done | ✅ Pass | quickstart.md defines executable verification; verification-log.md records real requests per route; no deployment this feature so no live-endpoint gate applies |
| IV. Secrets & Cloud Safety | ✅ Pass | Real settings file stays gitignored; example twin gains only a `CHANGE_ME` placeholder; secrets scan is an explicit gate (quickstart Scenario 8); no cloud resources created |
| V. Simplicity With Documented Intent | ✅ Pass | Simplest possible demonstration: one handler, stdlib only, zero new files/directories/dependencies; teaching purpose justified in chapter and spec |

Post-design re-check: no violations introduced. The design adds no abstraction,
no framework, no service. Complexity Tracking table stays empty.

## Project Structure

### Documentation (this feature)

```text
specs/003-configuration-settings/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output: decisions D1–D13 + probe evidence
├── data-model.md        # Phase 1 output: config entities + artifact rules
├── quickstart.md        # Phase 1 output: validation scenarios 1–8
├── contracts/
│   └── http-endpoints.md  # Phase 1 output: 3 endpoints, byte-pinned bodies
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

Single-project layout, unchanged in shape (AGENTS.md "actual" layout still
accurate — handlers remain in the entry-point file; `functions/`+`shared/`
extraction waits until a second helper truly exists):

```text
function_app.py                 # modified: + import os, + ConfiguredGreeting handler
local.settings.json.example     # modified: + "GreetingWord": "CHANGE_ME" in Values
local.settings.json             # UNTRACKED (gitignored): reader's real copy; never committed
docs/
├── 01-scaffold-project.md      # untouched
├── 02-entry-point.md           # untouched
└── 03-configuration.md         # new: the chapter
README.md                       # modified: chapter row + configured-greeting smoke check
tests/                          # stays empty this feature (research.md D11)
ruff.toml / host.json / requirements*.txt / .python-version   # untouched
```

**Structure Decision**: Keep everything in the existing single-project tutorial
layout. The feature touches exactly five tracked paths (four deliverables plus
spec artifacts); introducing source directories would violate constitution V
for zero teaching benefit at three handlers.

## Implementation Phases

Ordered so that every prose sentence is written after the behavior it describes
has been observed on this branch (FR-001), and verification closes the loop
(constitution III).

### Phase 1 — Teaching handler + example twin (code first)

1. Edit `function_app.py`: add `import os` to the import block; append the
   `ConfiguredGreeting` handler exactly as pinned in
   [contracts/http-endpoints.md](./contracts/http-endpoints.md) endpoint 3 /
   research.md D1. Both existing handlers stay byte-identical.
2. Edit `local.settings.json.example`: add `"GreetingWord": "CHANGE_ME"` to
   `Values` (FR-004).
3. Local smoke: copy twin → `func start` → run quickstart Scenario 2 matrix;
   requests #1–3 must be byte-identical to the REQ-02 contract, #4 returns the
   CHANGE_ME response.
4. Commit (small, concept-describing message per constitution workflow).

### Phase 2 — Edge-behavior evidence capture (input for the chapter)

Reproduce on the real branch working copy, recording verbatim outputs for the
chapter (all were observed in planning probes; this re-confirms on final code):

1. Restart-required semantics: edit value while running → no change → restart →
   change visible (quickstart Scenario 3).
2. Empty string ⇒ default response (Scenario 4.1).
3. Invalid JSON ⇒ capture exact startup error lines (Scenario 4.2), restore.
4. Missing `Values` ⇒ capture exact startup error lines (Scenario 4.3), restore.
5. Shell-export precedence demonstration (research.md D9) for the advanced note.

### Phase 3 — Chapter document `docs/03-configuration.md`

Write the beginner chapter grounded strictly in Phase 1–2 observations:

1. Concepts defined at/before first use: app setting, environment variable,
   connection string (US2 scenario 1).
2. Mechanism walkthrough: Values → env vars → `os.environ.get`, using the
   ConfiguredGreeting exercise; restart semantics taught explicitly (D3/D4).
3. Cloud mapping paragraph: same names become app settings in Azure;
   conceptual only, no resources created (spec assumption).
4. Connection strings: definition, why they share the file, observed
   `ConnectionStrings:<Alias>` env-var naming (D8); pointer to storage chapter.
5. Edge cases as observed: empty string (D5), invalid JSON with verbatim
   message + fix (D6), missing Values (D7), gitignore-vs-tracked lesson with
   un-track instructions (spec edge case 3), precedence note (D9).
6. Self-check exercise + answer key solvable from the chapter alone (FR-006);
   key must match live behavior (SC-005).

### Phase 4 — README accuracy (FR-008)

1. Add chapter-03 row to "What this teaches (so far)".
2. Add `/api/configured-greeting` curl example with expected default response
   to the run/smoke-check section. Nothing else changes (research.md D12).

### Phase 5 — Full verification gate + log

Execute all quickstart scenarios 1–8 for real:

1. Clean-checkout simulation incl. zero-manual-edit twin copy (Scenario 1).
2. Full route matrix with byte-exact comparisons (Scenario 2).
3. Configuration change cycle (Scenario 3) and edge cases (Scenario 4).
4. Excerpt fidelity diff: chapter python blocks vs `function_app.py` (Scenario 5).
5. Self-check answer key vs live behavior (Scenario 6).
6. `ruff check . && ruff format --check .` (Scenario 7).
7. Secrets scan over tracked files (Scenario 8, SC-002).
8. Write `specs/003-configuration-settings/verification-log.md` documenting
   every executed request and observation (SC-003).

## Complexity Tracking

> Fill ONLY if Constitution Check has violations that must be justified.

None — all five principles pass pre- and post-design; no deviations to justify.
