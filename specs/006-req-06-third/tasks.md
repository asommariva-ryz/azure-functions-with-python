# Tasks: Third-party dependencies

**Input**: Design documents from `/specs/006-req-06-third/`

**Prerequisites**: plan.md ✅ · spec.md ✅ · research.md ✅ · data-model.md ✅ · quickstart.md ✅

**Tests**: pytest suite from REQ-04/REQ-05 remains green and unchanged; no new automated test tasks are included in this requirement (the chapter introduces manual curl smoke checks and documents the new dependency; automated tests will arrive with the first truly new logic in REQ-07).

**Organization**: Tasks grouped by phase; phases ordered so the third-party package addition is minimal and teaching-motivated (FR-004). Mapping table ties every phase back to plan.md's two implementation phases.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to ([US1], [US2], [US3], [US4])
- Descriptions include exact file paths and/or exact commands with expected outcomes

## Plan-Phase Mapping

| plan.md phase | Where in this file | Tasks |
|---------------|--------------------|-------|
| Phase 0 — Outline & Research | Phase 0 | T001–T003 |
| Phase 1 — Design & Contracts | Phase 1 | T004–T010 |

---

## Phase 0: Outline & Research

**Purpose**: Ground every design decision in live probe evidence.

- [ ] T001 Probe the exact `func.HttpRequest` constructor for the new `ExternalData` endpoint: `method="GET"`, `url="/api/external-data"`, `body=b""` (no body for GET); verify `requests.get("https://httpbin.org/get")` works in a plain Python script outside Azure Functions first (US1).
- [ ] T002 Probe `requests.get("https://httpbin.org/get")` JSON flow: import requests; r = requests.get("https://httpbin.org/get"); r.json() returns dict with "url", "args", "headers", "origin", "url" keys (US1).
- [ ] T003 Probe error handling when network unavailable: try/except around requests.get() with timeout; verify the handler returns 502 or appropriate error body (US2).

**Checkpoint**: Research evidence captured; all three probe scripts run green.

---

## Phase 1: Design & Contracts

**Purpose**: Add the new function, update contracts and docs.

- [ ] T004 Edit `function_app.py`: add `ExternalData` handler using `import requests` and `requests.get("https://httpbin.org/get")`; return JSON response with `source` and `fetched` fields; handle network errors gracefully (FR-004, US2).
- [ ] T005 Edit `requirements.txt`: add `requests>=2.31.0` (FR-008, reproducible env principle).
- [ ] T006 Run `ruff check . && ruff format --check .`; both must pass with the new import and handler (FR-007, SC-004).
- [ ] T007 Edit `contracts/http-endpoints.md`: add pinned contract for `ExternalData` (GET /api/external-data → 200 with JSON {source, fetched}; 502 if network error); restate all 5 prior handlers unchanged.
- [ ] T008 Create `docs/06-third-party.md` chapter following chapter-01 conventions: what we'll build, prerequisites recap, the ExternalData function (teaching justification per FR-004), full request/response matrix with captured outputs (US1), edge cases (network unavailable → 502, SC-001), self-check exercise + answer key (FR-006, SC-005).
- [ ] T009 Edit `README.md`: add chapter-06 row to "What this teaches (so far)" table; add `/api/external-data` curl example with expected response to run/smoke-check section; touch nothing else (FR-008).

**Checkpoint**: Code additions green; chapter complete; excerpts exact; lint green.

---

## Phase 5: Full Verification Gate (Definition of Done)

- [ ] T010 Clean-copy gate: `git archive HEAD | tar -x -C <tmpdir>` → venv → install runtime+dev (including `requests`) → cp twin → `pytest -q` → `ruff check . && ruff format --check .` → `func start` → run the full request matrix (Scenarios 1–2 from quickstart); all return contracted responses (SC-001).
- [ ] T011 Excerpt fidelity diff: chapter python blocks vs `function_app.py` (Scenario 5) — 100% byte-exact match (SC-002).
- [ ] T012 Answer key vs live behavior (Scenario 4): every self-check question answered from the chapter alone matches the live app (SC-005).
- [ ] T013 Secrets scan over tracked files (Scenario 6, SC-002); kill hosts; port 7071 free; working tree committed on feature branch (constitution workflow §1).

**Checkpoint**: All gates green = feature done.