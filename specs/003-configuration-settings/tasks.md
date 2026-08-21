# Tasks: Configuration & Settings

**Input**: Design documents from `/specs/003-configuration-settings/`

**Prerequisites**: plan.md ✅ · spec.md ✅ · research.md ✅ · data-model.md ✅ · contracts/http-endpoints.md ✅ · quickstart.md ✅

**Tests**: No automated test tasks are included. Per plan.md (Technical Context → Testing) the teaching handler is declarative configuration plumbing with no unit-testable logic beyond `os.environ.get`; verification is the documented manual smoke gate in quickstart.md scenarios 1–8 (constitution III permits this), recorded in verification-log.md. Automated tests arrive with REQ-04.

**Organization**: Tasks grouped by phase; phases ordered code-first so the chapter documents only proven behavior (FR-001). Mapping table ties phases to plan.md's five implementation phases.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to ([US1], [US2], [US3])
- Descriptions include exact file paths and/or exact commands with expected outcomes

## Path Conventions

Single Azure Functions project at repository root: `function_app.py`,
`host.json`, `docs/`, `tests/` (still empty until REQ-04).

## Plan-Phase Mapping

| plan.md phase | Where in this file | Tasks |
|---------------|--------------------|-------|
| Phase 1 — Teaching handler + example twin | Phase 1 | T001–T004 |
| Phase 2 — Edge-behavior evidence capture | Phase 2 | T005–T007 |
| Phase 3 — Chapter document | Phase 3 | T008–T010 |
| Phase 4 — README accuracy | Phase 4 | T011 |
| Phase 5 — Full verification gate + log | Phase 5 | T012–T014 |

---

## Phase 1: Teaching Handler + Example Twin (Code First)

**Purpose**: Make configuration observable: one new handler reading `GreetingWord` from the environment at request time, default fallback when unset.

- [x] T001 Edit `function_app.py`: add `import os` to the import block and append the `ConfiguredGreeting` handler exactly as pinned in contracts/http-endpoints.md endpoint 3 / research.md D1 (route `configured-greeting`, reads `os.environ.get("GreetingWord")` at request time, falls back to documented default); `HttpExample` and `Greet` stay byte-identical (FR-002, FR-003)
- [x] T002 Edit `local.settings.json.example`: add `"GreetingWord": "CHANGE_ME"` inside `Values`; keep all existing keys untouched (FR-004)
- [x] T003 Local smoke per quickstart Scenario 2: copy twin → real file, `func start`, run route matrix; requests #1–#3 byte-identical to REQ-02 contract, #4 (`GET /api/configured-greeting`) returns the CHANGE_ME response (US1, FR-003)
- [x] T004 Run `ruff check . && ruff format --check .`; both pass; commit phase work with concept-describing message (FR-007)

**Checkpoint**: Three routes served; new endpoint reflects setting value; lint green.

---

## Phase 2: Edge-Behavior Evidence Capture

**Purpose**: Re-confirm on final code every behavior the chapter will document; capture verbatim outputs.

- [x] T005 Restart-required semantics + empty string per quickstart Scenario 3 and Scenario 4.1: edit `GreetingWord` while host runs → no change → restart → change visible; set `""` → restart → DEFAULT response applies (observed behavior per research D5, correcting the spec's present-but-empty hypothesis) (US1)
- [x] T006 Failure modes per Scenario 4.2/4.3: invalid JSON in local settings → capture exact startup error lines verbatim → restore valid file; missing `Values` key → capture exact startup error lines → restore (US2)
- [x] T007 Shell-export precedence demonstration per research D9 (export `GreetingWord` in shell, start host, observe exported value wins) for the chapter's advanced note; record all Phase 2 outputs verbatim for T008 (US2)

**Checkpoint**: Every documented edge case has fresh captured evidence on final code.

---

## Phase 3: Chapter Document

**Purpose**: The deliverable — beginner chapter grounded strictly in Phases 1–2 observations.

- [ ] T008 Write `docs/03-configuration.md` sections covering: concepts defined at/before first use (app setting, environment variable, connection string); mechanism walkthrough Values → env vars → `os.environ.get` using ConfiguredGreeting; restart semantics taught explicitly; cloud mapping paragraph (app settings, conceptual only, no resources); connection strings incl. observed `ConnectionStrings:<Alias>` env-var naming; python excerpts copied byte-for-byte from committed `function_app.py` (FR-001, FR-005, US2)
- [ ] T009 Write chapter edge-case section as observed: empty string ⇒ default (D5), invalid JSON with verbatim message + fix (D6), missing Values (D7), gitignore-vs-tracked lesson with un-track instructions (spec edge case 3), shell precedence note (D9) (US2)
- [ ] T010 Write self-check exercise + answer key solvable from the chapter alone; verify key matches live behavior before committing (FR-006, SC-005)

**Checkpoint**: Chapter complete; excerpts exact; answer key verified live.

---

## Phase 4: README Accuracy

- [ ] T011 Edit `README.md`: add chapter-03 row to "What this teaches (so far)" table; add `/api/configured-greeting` curl example with expected default response to run/smoke-check section; touch nothing else (FR-008)

---

## Phase 5: Full Verification Gate + Log

**Purpose**: Execute quickstart scenarios 1–8 for real; record evidence.

- [ ] T012 Clean-checkout simulation (Scenario 1): `git archive HEAD | tar -x -C <tmpdir>` → venv → install → zero-manual-edit twin copy → `func start` → three routes listed and served (SC-001)
- [ ] T013 Gates: full route matrix byte-exact comparisons (Scenario 2); configuration change cycle (Scenario 3); excerpt fidelity diff of chapter python blocks vs committed code (Scenario 5); self-check answer key vs live app (Scenario 6); `ruff check . && ruff format --check .` (Scenario 7); secrets scan over tracked files (Scenario 8) — write `specs/003-configuration-settings/verification-log.md` documenting every executed request and observation (SC-002, SC-003, SC-004)
- [ ] T014 Kill background hosts, verify port 7071 free, working tree fully committed on feature branch (constitution workflow §1)

**Checkpoint**: All gates green = feature done.
