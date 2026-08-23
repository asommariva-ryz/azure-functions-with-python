# Tasks: REST API Endpoints

**Input**: Design documents from `/specs/005-req-05-rest/`

**Prerequisites**: plan.md ✅ · spec.md ✅ · research.md ✅ · data-model.md ✅ · contracts/http-endpoints.md ✅ · quickstart.md ✅

**Tests**: pytest suite from REQ-04 remains green and unchanged; no new automated test tasks are included in this requirement (the chapter introduces manual curl smoke checks and documents the API surface; automated tests will arrive with the first truly new logic in REQ-06).

**Organization**: Tasks grouped by phase; phases ordered so code additions are minimal and teaching-motivated (FR-004). Mapping table ties every phase back to plan.md's two implementation phases.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to ([US1], [US2], [US3], [US4])
- Descriptions include exact file paths and/or exact commands with expected outcomes

## Plan-Phase Mapping

| plan.md phase | Where in this file | Tasks |
|---------------|--------------------|-------|
| Phase 0 — Outline & Research | Phase 0 | T001–T003 |
| Phase 1 — Design & Contracts | Phase 1 | T004–T009 |

---

## Phase 0: Outline & Research

**Purpose**: Ground every design decision in live probe evidence.

- [x] T001 Probe the exact `func.HttpRequest` constructor for new endpoints: `body` is required keyword-only bytes; verify POST JSON body flow works with `json.dumps(...).encode()`; confirm `route_params` extraction for path params (US1).
- [x] T002 Probe POST /tasks JSON body handling: construct `func.HttpRequest(method="POST", url="/api/tasks", params={}, body=json.dumps({"title":"Buy milk"}).encode())` and call the handler directly; assert 201 created response with body containing the task title (US1).
- [x] T003 Probe path-param handling: construct `func.HttpRequest(method="GET", url="/api/tasks/42", route_params={"task_id":"42"}, body=b"")` and call the handler directly; assert 200 with the task whose id is 42 (US1).

**Checkpoint**: Research evidence captured; all three probe scripts run green.

---

## Phase 1: Design & Contracts

**Purpose**: Add the new endpoints to the codebase, update docs and contracts.

- [x] T004 Edit `function_app.py`: add two new HTTP functions (`ListTasks` and `CreateTask`) below the existing `ConfiguredGreeting` handler, keeping all three prior handlers byte-identical (FR-003). `ListTasks` handles `GET /api/tasks` (returns in-memory list); `CreateTask` handles `POST /api/tasks` (reads JSON body, appends to list, returns 201).
- [x] T005 Edit `contracts/http-endpoints.md`: add pinned contracts for `ListTasks` (GET /api/tasks → 200 with list) and `CreateTask` (POST /api/tasks → 201 with created task; 400 if JSON missing title); restate HttpExample/Greet/ConfiguredGreeting unchanged.
- [x] T006 Run `ruff check . && ruff format --check .`; both must pass with the new handler additions (FR-007, SC-004).
- [x] T007 Create `docs/05-rest-api.md` chapter following chapter-01 conventions: what we'll build, prerequisites recap, the two new functions (teaching justification per FR-004), full request matrix with captured outputs (US1), edge cases (400 missing title, 404 unknown route), self-check exercise + answer key (FR-006, SC-005).
- [x] T008 [P] Write chapter sections on status codes: 200 OK, 201 Created, 400 Bad Request (validation), 404 Not Found — each with a real captured example from the running host (US1, SC-001).
- [x] T009 Edit `README.md`: add chapter-05 row to "What this teaches (so far)" table; add `/api/tasks` and `/api/tasks/{id}` curl examples with expected responses to run/smoke-check section; touch nothing else (FR-008).

**Checkpoint**: Code additions green; chapter complete; excerpts exact; lint green.

---

## Phase 5: Full Verification Gate (Definition of Done)

- [ ] T010 Clean-copy gate: `git archive HEAD | tar -x -C <tmpdir>` → venv → install → `pytest -q` → `ruff check . && ruff format --check .` → `func start` → run the full request matrix (Scenarios 1–2 from quickstart); all return contracted responses (SC-001).
- [ ] T011 Excerpt fidelity diff: chapter python blocks vs `function_app.py` (Scenario 5) — 100% byte-exact match (SC-002).
- [ ] T012 Answer key vs live behavior (Scenario 4): every self-check question answered from the chapter alone matches the live app (SC-005).
- [ ] T013 Secrets scan over tracked files (Scenario 6, SC-002); kill hosts; port 7071 free; working tree committed on feature branch (constitution workflow §1).

**Checkpoint**: All gates green = feature done.