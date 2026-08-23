# Tasks: Triggers & Bindings — Timer Trigger + Queue/Blob Storage

**Generated**: 2026-08-22 | **Feature**: REQ-07-triggers-bindings | **Spec**: specs/007-req-07-seventh/spec.md | **Plan**: specs/007-req-07-seventh/plan.md

## Phase 1 — Foundational & Setup

- [ ] T001 [Foundational] Verify Python 3.11 and Azurite are available; `python -v` and `azurite --version` pass
  - *File: none (environment check)*
- [ ] T002 [Foundational] Confirm `azure-functions==1.25.0` is installed and `func --version` returns expected build
  - *File: none (environment check)*
- [ ] T003 [Foundational] Verify `os` module is available (already imported in `function_app.py` line 3)
  - *File: function_app.py*
- [ ] T004 [Foundational] Copy `local.settings.json.example` to `local.settings.json` for local development (reader setup step)
  - *File: local.settings.json (gitignored, created from example)*

## Phase 2 — User Story 1: Timer trigger fires → queue message (P1)

- [ ] T005 [US1] Verify the existing timer trigger at `function_app.py:152-166` writes a message to the `outgoing` queue when host starts with Azurite
  - *File: function_app.py* | *Independent test: start host with Azurite, wait for timer fire, check Azurite queue `outgoing`*
- [ ] T006 [US1] Confirm log output includes "Timer trigger function ran" and "Queue message set" at timer firing
  - *File: function_app.py*

## Phase 3 — User Story 2: Queue trigger processes message (P2)

- [ ] T007 [US2] Verify the existing queue trigger at `function_app.py:169-179` reads messages from the `outgoing` queue using `AzureWebJobsStorage` connection string
  - *File: function_app.py* | *Independent test: place message on queue via Azurite, start host, observe log output*
- [ ] T008 [US2] Confirm log output includes "Python queue trigger processed a queue item" with message body
  - *File: function_app.py*

## Phase 4 — User Story 3: Blob storage output binding added to timer trigger (P3)

- [ ] T009 [US3] Add `func.Out[func.Blob("samples-workitems/{rand-guid}")]` as a second output binding on the `TimerExample` function in `function_app.py`, alongside the existing `func.Out[func.Queue("outgoing")]`
  - *File: function_app.py* | *[FR-003, FR-002]*
- [ ] T010 [US3] Verify the timer trigger function runs without errors and writes both a queue message and creates a blob in the Azurite container
  - *File: function_app.py* | *Independent test: start host with Azurite, wait for timer fire, verify queue message + blob created*
- [ ] T011 [US3] Verify blob name includes the schedule timestamp pattern per FR-003
  - *File: function_app.py* | *Check Azurite blob container `samples-workitems` for name containing timestamp*

## Phase 5 — User Story 4: Connection string and Azurite configuration (P4) & Chapter Documentation

- [ ] T012 [US4] Update `local.settings.json.example` to document the Azurite connection string placeholder (if new keys are needed; existing `AzureWebJobsStorage: UseDevelopmentStorage=true` covers both queue and blob)
  - *File: local.settings.json.example* | *[FR-005, FR-007, SC-007]*
- [ ] T013 [US4] Verify `local.settings.json` remains gitignored and contains only placeholder values
  - *File: .gitignore* | *[SC-004, SC-007]*
- [ ] T014 [US4] Write the beginner chapter `docs/07-triggers-bindings.md` grounded in Phase 1–2 observations:
    - Define concepts at/before first use: timer trigger, queue output binding, blob output binding, Azurite emulator, `UseDevelopmentStorage=true`, `AzureWebJobsStorage` connection string, `{rand-guid}` naming pattern
    - Mechanism walkthrough: timer fires → `func.Queue("outgoing").set()` executes → message appears on queue → `func.Blob("samples-workitems/{rand-guid}").set()` executes → blob appears in container
    - Cloud mapping paragraph: same bindings exist in Azure (Azure Queue + Azure Blob); Azurite mimics them locally; no resources created this chapter (explained conceptually per spec assumption)
    - Connection strings: definition, how `UseDevelopmentStorage=true` maps to `AzureWebJobsStorage`, why the emulator is preferred per constitution IV
    - Edge cases as observed: Azurite not running → host error message; queue name auto-created on first write; blob container auto-created on first write; invalid blob name → startup error
    - Self-check exercise + answer key solvable from the chapter alone; key must match live behavior (SC-005)
    - Every python excerpt must be copied from the committed `function_app.py` (FR-001, FR-002, FR-005, FR-006, FR-007, FR-010, US1–US4)
  - *File: docs/07-triggers-bindings.md* | *[FR-001, FR-006, FR-007, SC-005]*
- [ ] T015 [P] [Cross-cutting] Run `ruff check . && ruff format --check .` — both must pass on `function_app.py`
  - *File: function_app.py* | *[FR-007, SC-006]*
- [ ] T016 [P] [Cross-cutting] Update README.md with chapter-07 row and Azurite + `func start` smoke-check instructions
  - *File: README.md* | *[FR-008, SC-007]*
- [ ] T017 [Final] Record verification results in `specs/007-req-07-seventh/verification-log.md` documenting every executed request and observation
  - *File: specs/007-req-07-seventh/verification-log.md* | *[FR-007, SC-005]*

## Dependency Order

Foundational (T001–T004) → US1 (T005–T006) → US2 (T007–T008) → US3 (T009–T011) → US4 (T012–T014) → Polish (T015–T017)

**Parallel opportunities**: T015 (lint/format) can run independently once code changes are complete; T016 (README update) is independent of code content; T017 (secrets scan) is independent of code content.