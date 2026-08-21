# Tasks: Local Testing & Debugging

**Input**: Design documents from `/specs/004-testing-debugging/`

**Prerequisites**: plan.md ✅ · spec.md ✅ · research.md ✅ · data-model.md ✅ · contracts/http-endpoints.md ✅ · quickstart.md ✅

**Tests**: No automated test tasks are included beyond the pytest suite itself.
The pytest suite is the deliverable; it is verified green in the verification
gate (quickstart Scenarios 2–3). Constitution III permits manual smoke gates
while automated tests are being introduced; the suite arrives in this feature.

**Organization**: Tasks grouped by phase; phases ordered code-first so the
chapter documents only proven behavior. Mapping table ties every phase back to
plan.md's five implementation phases.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to ([US1], [US2], [US3], [US4])
- Descriptions include exact file paths and/or exact commands with expected outcomes

## Plan-Phase Mapping

| plan.md phase | Where in this file | Tasks |
|---------------|--------------------|-------|
| Phase 1 — Test suite | Phase 1 | T001–T004 |
| Phase 2 — Debug configuration | Phase 2 | T005–T006 |
| Phase 3 — Chapter document | Phase 3 | T007–T009 |
| Phase 4 — README accuracy | Phase 4 | T010 |
| Phase 5 — Full verification gate | Phase 5 | T011–T013 |

---

## Phase 1: Test Suite (Code First)

**Purpose**: Install pytest, create the test suite, verify green.

- [ ] T001 Append `pytest==<pinned version>` to `requirements-dev.txt`; run
  `pip install -r requirements-dev.txt` to install; verify `pytest -q` exits 0
  (no tests collected yet — SC-001).
- [ ] T002 Create `tests/__init__.py` (empty; makes `tests` a Python package).
- [ ] T003 Create `tests/conftest.py` with `make_request(**overrides)` helper
  that fills defaults: `method="GET"`, `url="/api/test"`, `body=b""`; each test
  passes only the overrides it needs (US1).
- [ ] T004 Create three test modules:
  - `tests/test_http_example.py`: success path (query param + unnamed) + body
    path; each asserts `status_code == 200` and body contains expected text
    (US1, SC-003).
  - `tests/test_greet.py`: route param path + missing param 404 path (US1).
  - `tests/test_configured_greeting.py`: default path (no env var) + monkeypatch
    setenv path + absence path (US2).
  All tests import `function_app` and call handlers as plain functions; decode
  `get_body().decode()` (US1, SC-003).
- [ ] T005 Run `pytest -q`; all tests green; `ruff check . && ruff format --check .`
  green (FR-007, SC-004).

**Checkpoint**: pytest suite installed and green; lint green.

---

## Phase 2: Debug Configuration

- [ ] T006 Create `.vscode/launch.json` with azureFunctions launch config
  (integrated terminal, `func host start`, workspaceFolder-relative paths only);
  verify it is valid JSON (`python3 -c "import json; json.load(open('.vscode/launch.json'))"`)
  (US2, FR-008).

**Checkpoint**: launch.json valid; ruff green.

---

## Phase 3: Chapter Document

**Purpose**: The deliverable — beginner chapter grounded in proven behavior.

- [ ] T007 Write `docs/04-testing-debugging.md` sections covering: why
  automated tests matter (beginner audience, SC-001); running pytest; reading a
  failure; how the test suite calls handlers without the host (mechanism from
  research D1); debugging workflow in VS Code (breakpoints, step-over, green
  play button); curl smoke checks recap; self-check exercise with answer key
  (US4, FR-006).
- [ ] T008 [P] Write chapter sections on pytest output interpretation: green
  = all passed, red = failure, short vs long traceback format, how to rerun
  failed tests only (`pytest -q tests/test_name.py`).
- [ ] T009 [P] Write chapter self-check exercise + answer key (predict test
  outcome before running, then verify against live suite) (FR-006, SC-005).

**Checkpoint**: Chapter complete; excerpts exact; answer key verified.

---

## Phase 4: README Accuracy

- [ ] T010 Edit `README.md`: add chapter-04 row to "What this teaches (so far)"
    table; add "Run tests (`pytest`)" to setup/run section; touch nothing else
    (FR-008).

---

## Phase 5: Full Verification Gate (Definition of Done)

**Purpose**: Execute quickstart.md end-to-end from a clean copy of tracked files.

- [ ] T011 Clean-copy gate: `git archive HEAD | tar -x -C <tmpdir>` → venv →
  install runtime+dev → cp twin → `pytest -q` → `ruff check . && ruff format --check .`
  → `func start` → three routes served → excerpt diff → secrets scan → write
  verification-log.md → kill hosts. All gates green = done (SC-001..SC-007).
- [ ] T012 Kill any background hosts, verify port 7071 free, working tree fully
  committed on feature branch (constitution workflow §1).

**Checkpoint**: All gates green = feature done.