# Tasks: Python Entry Point & Programming Model Chapter

**Input**: Design documents from `/specs/002-entry-point/`

**Prerequisites**: plan.md ✅ · spec.md ✅ · research.md ✅ · data-model.md ✅ · contracts/http-endpoints.md ✅ · quickstart.md ✅

**Tests**: No automated test tasks are included. Per plan.md (Technical Context → Testing) there is still no unit-testable project logic beyond declarative handlers; verification is the documented manual smoke gate in quickstart.md (constitution III permits this), with results recorded in verification-log.md per SC-003. `pytest` arrives with the first behavior-bearing requirement.

**Organization**: Tasks are grouped by phase; phases are ordered so the chapter can only describe behavior already proven live (FR-002). A mapping table ties every phase back to plan.md's five implementation phases.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to ([US1], [US2], [US3], [US4])
- Descriptions include exact file paths and/or exact commands with expected outcomes

## Path Conventions

Single Azure Functions project at repository root (no `src/`): `function_app.py`,
`host.json`, `docs/`, `tests/` (still empty), matching plan.md's Structure
Decision.

## Plan-Phase Mapping

| plan.md phase | Where in this file | Tasks |
|---------------|--------------------|-------|
| Phase 1 — Extend the entry point | Phase 1 | T001–T003 |
| Phase 2 — Prove behavior live | Phase 2 | T004–T006 |
| Phase 3 — Write the chapter | Phase 3 | T007–T010 |
| Phase 4 — Keep README accurate | Phase 4 | T011 |
| Phase 5 — Final verification gate | Phase 5 | T012–T014 |

---

## Phase 1: Extend the Entry Point with the Teaching Handler

**Purpose**: Make routing demonstrable: exactly one minimal addition (`Greet`, route `greet/{name}`) below the byte-identical `HttpExample`.

- [x] T001 Edit `function_app.py`: append the `Greet` handler exactly as designed in research.md D1/D8 (route `greet/{name}`, reads `req.route_params["name"]`, response self-identifies the answering handler); leave `HttpExample` byte-identical (FR-004, research D1)
- [x] T002 Run `ruff check . && ruff format --check .`; both must pass with zero errors (FR-009, SC-004)
- [x] T003 Confirm no other file changed: `git status --short` lists only `function_app.py` (plan.md Project Structure)

**Checkpoint**: Entry point has two functions; lint green; nothing else touched.

---

## Phase 2: Prove the Behavior Live and Log It

**Purpose**: Every documented route exercised with a real request before any prose is written (FR-003, SC-003).

- [ ] T004 Start host in background (`func start`, venv active); confirm startup listing shows BOTH functions with their URLs (`HttpExample: .../api/HttpExample`, `Greet: .../api/greet/{name}`); kill host afterwards (US1, US3)
- [ ] T005 Execute the full request matrix from quickstart.md Scenario 2 against the running host: GET `/api/HttpExample?name=Tutorial` → 200 contracted body; GET `/api/HttpExample` → 200 contracted body; GET `/api/greet/Alice` → 200 self-identifying body; GET `/api/greet` → 404 empty; GET `/api/nosuchroute` → 404 empty; plus research.md's URL-decoding probe `GET /api/greet/Alice%20B` → 200 decoded body; confirm host log shows `Executing 'Functions.<Name>'` per request (US1, SC-001)
- [ ] T006 Record every request + observed status/body/log line in `specs/002-entry-point/verification-log.md` dated today (SC-003)

**Checkpoint**: All five requests return contracted responses; evidence logged.

---

## Phase 3: Write the Chapter

**Purpose**: The deliverable itself — beginner chapter grounded in proven behavior.

- [ ] T007 Write `docs/02-entry-point.md` sections 1–4 following chapter-01 conventions (numbered sections, commands + verbatim outputs, "What just happened" boxes): what we'll build, prerequisites recap, adding the Greet function (with teaching justification restated per FR-004), run + full request matrix with captured outputs (US1, FR-002)
- [ ] T008 [P] Write chapter sections 5–7: line-by-line walkthrough of `function_app.py` with excerpts copied byte-for-byte from the committed file (imports, logger, `app = func.FunctionApp()`, decorator anatomy, handler signature, response construction); every non-obvious term defined at first use (FR-006, FR-007, SC-002)
- [ ] T009 [P] Write chapter sections 8–10: conceptual host-loading explanation grounded ONLY in observable startup listing + per-request log lines from Phase 2 (FR-005); the four edge cases as observed in research.md D7 with real messages (404 unknown route, duplicate-route conflict, index failure, EOL log quirk); predict-then-verify self-check exercise + answer key solvable from the chapter alone (FR-010, SC-005, US4)
- [ ] T010 Verify every python excerpt in the chapter matches the committed file byte-for-byte (diff or scripted extraction); fix any drift found (SC-002)

**Checkpoint**: Chapter complete; documents only proven behavior; excerpts exact.

---

## Phase 4: Keep the README Accurate

- [ ] T011 Edit `README.md`: add chapter-02 row to the "what this teaches" table and extend the run/smoke-check section with the greet URL example; touch nothing else; every README-documented route returns its documented response (FR-008)

---

## Phase 5: Final Verification Gate (Definition of Done)

**Purpose**: Execute quickstart.md end-to-end from a clean copy of tracked files.

- [ ] T012 Clean-copy gate: `git archive HEAD | tar -x -C <tmpdir>` → venv → install → cp settings example → `func start` → run the full Scenario 2 matrix; all return contracted responses (SC-001)
- [ ] T013 Consistency gates: excerpt-diff check (Scenario 3), answer-key vs live app (Scenario 4), `ruff check . && ruff format --check .` (Scenario 5), secrets regression scan (Scenario 6); append results to verification-log.md (SC-002, SC-004, SC-005)
- [ ] T014 Kill any background hosts, verify port 7071 free, working tree committed on feature branch (constitution workflow §1)

**Checkpoint**: All gates green = feature done.
