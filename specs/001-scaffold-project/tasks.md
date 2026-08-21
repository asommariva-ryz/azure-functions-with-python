# Tasks: Scaffold the Azure Functions Python Project

**Input**: Design documents from `/specs/001-scaffold-project/`

**Prerequisites**: plan.md ✅ · spec.md ✅ · research.md ✅ · data-model.md ✅ · contracts/http-endpoint.md ✅ · quickstart.md ✅

**Tests**: No automated test tasks are included. Per plan.md (Technical Context → Testing) and research.md D7, this feature contains zero unit-testable logic (template code only); verification is the documented manual smoke gate defined in quickstart.md, which constitution III explicitly permits. `pytest` arrives with the first behavior-bearing requirement.

**Organization**: Tasks are grouped by user story so each story is independently implementable and testable. Execution order places US3's file-creating tasks before US2's documentation finalization, because the chapter must explain every tracked file (see Dependencies). A mapping table below ties every phase back to plan.md's six implementation phases.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to ([US1], [US2], [US3])
- Descriptions include exact file paths and/or exact commands with expected outcomes

## Path Conventions

Single Azure Functions project at repository root (no `src/`): `function_app.py`,
`host.json`, `docs/`, `tests/` (empty at this stage), matching plan.md's
Structure Decision.

## Plan-Phase Mapping

| plan.md phase | Where in this file | Tasks |
|---------------|--------------------|-------|
| Phase 1 — Scaffold with official tooling | Phase 1 + Phase 2 | T001–T004 |
| Phase 2 — Create the template HTTP function | Phase 2 (realized in Phase 3) | T005–T008 |
| Phase 3 — Pin runtime and dependencies | Phase 4 (US3) | T010–T012 |
| Phase 4 — Secrets hygiene | Phase 4 (US3) | T013–T014 |
| Phase 5 — Documentation | Phase 5 (US2) | T016–T019 |
| Phase 6 — Verification gate | Phase 4 (dry-run) + Phase 6 | T015, T020–T022 |

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirm the toolchain and starting state before any scaffolding (maps to plan.md Phase 1 preconditions).

- [x] T001 Verify toolchain prerequisites at repo root: `python3.11 --version` prints 3.11.x (reference: 3.11.16) and `func --version` prints 4.x (reference: 4.13.0); record both outputs for reuse in `docs/01-scaffold-project.md` (supports SC-003; spec edge case 2)
- [x] T002 [P] Confirm clean starting state on branch `REQ-01-scaffold-project`: `git status --short` shows no unrelated changes, and the pre-existing root `.gitignore` already ignores `local.settings.json`, `.env`, and `.venv/` (plan.md Project Structure; research.md D5)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Create the Function App and its single HTTP function. MUST complete before any user story begins (maps to plan.md Phases 1–2).

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [x] T003 Run `func init . --python --worker-runtime python` at repo root; confirm the generated v2-model artifacts exist exactly as listed in plan.md: `function_app.py`, `host.json`, `requirements.txt`, `local.settings.json`, `.vscode/extensions.json` (FR-001)
- [x] T004 Append `.python_packages/` to the root `.gitignore`; verify `func init` left the pre-existing curated entries untouched (research.md D5; plan.md Phase 1)
- [x] T005 [P] Run `func new --name HttpExample --template "HTTP trigger" --language python --authlevel anonymous`; confirm the decorated handler was appended into `function_app.py` (route `HttpExample`, `@app.route` decorator, no per-function folder) and capture these FR-009 programming-model facts for the documentation tasks (plan.md Phase 2; research.md D2)

**Checkpoint**: Function App exists with exactly one HTTP-triggered function (`HttpExample`); host not yet started.

---

## Phase 3: User Story 1 — Reader creates and runs their first Azure Function locally (Priority: P1) 🎯 MVP

**Goal**: The local Functions host serves the template function; an HTTP GET returns its greeting.

**Independent Test**: From a clean checkout, run the documented setup commands, start the host with `func start`, send `GET http://localhost:7071/api/HttpExample?name=<name>`, and observe a success status containing the greeting text.

### Tests for User Story 1

None (see **Tests** note at top): verification is the manual smoke sequence below, per plan.md Testing section and research.md D7.

### Implementation for User Story 1

- [x] T006 [US1] Create the isolated environment and install runtime dependencies at repo root: `python3.11 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`; confirm the install succeeds into `.venv` (FR-003 installability; exact pins land in US3)
- [x] T007 [US1] Start the local host with `func start`; confirm logs show `Worker process started and initialized.` and a Functions listing containing `HttpExample: http://localhost:7071/api/HttpExample` (~4 s startup observed in research.md) (FR-004)
- [x] T008 [US1] Execute the contract checks from contracts/http-endpoint.md against the running host: `curl -i "http://localhost:7071/api/HttpExample?name=Tutorial"` → HTTP 200, body `Hello, Tutorial. This HTTP triggered function executed successfully.`; `curl -i "http://localhost:7071/api/HttpExample"` → HTTP 200, body starting `This HTTP triggered function executed successfully. Pass a name` (FR-004)
- [x] T009 [US1] While the host is up, reproduce the three spec edge cases and capture evidence for the chapter: (a) attempt a second `func start` to trigger the port-7071 bind error, then demonstrate the `func start --port 7072` workaround; (b) observe the harmless "Python 3.9 reached EOL" log line and confirm the venv interpreter with `python --version` inside the activated venv; (c) run `which python` to show it points into `.venv` (research.md Q1–Q3; feeds T017; SC-003)

**Checkpoint**: User Story 1 works end-to-end — code → running host → observable greeting. Commands are executed directly here; the README-following variant of the same flow is re-run in Phase 6 to satisfy SC-001.

---

## Phase 4: User Story 3 — Environment is reproducible on another machine (Priority: P3)

*Executed before US2's finalization: the chapter (US2) must explain the files this story creates — see Dependencies.*

**Goal**: The exact working environment can be rebuilt from committed files only: pinned runtime, pinned manifest, documented commands, no secrets.

**Independent Test**: In a directory containing only tracked files, run the setup commands, `func start`, and the T008 curl checks — behavior is identical to US1 without consulting anything outside the repository.

### Implementation for User Story 3

- [x] T010 [P] [US3] Commit `.python-version` containing the single line `3.11.16` (FR-002; research.md D3)
- [x] T011 [P] [US3] Pin `requirements.txt` to `azure-functions==1.25.0`, keeping the tool's commented OpenTelemetry block for later chapters (FR-003; research.md D4)
- [x] T012 [P] [US3] Create `requirements-dev.txt` containing `ruff==0.16.4` and verify it installs with `pip install -r requirements-dev.txt` (dev-only lint gate; justification in plan.md Phase 3 per constitution V) (FR-003)
- [x] T013 [P] [US3] Create `local.settings.json.example` mirroring the generated `local.settings.json` structure with placeholder-safe values, keeping `AzureWebJobsStorage: "UseDevelopmentStorage=true"` unchanged (emulator directive, not a secret) (FR-005; research.md D5/D6)
- [x] T014 [US3] Verify secrets hygiene per quickstart.md Scenario 3: `git status --short` does not list `local.settings.json`; `git ls-files | grep local` lists only `local.settings.json.example`; the quickstart secret-pattern grep over tracked files finds no `AccountKey` or `*.core.windows.net` connection strings (FR-005, SC-002)
- [x] T015 [US3] Reproducibility dry-run (SC-004): export only tracked files to a temp directory (`git archive HEAD | tar -x -C "$TMPDIR/fresh"`), run venv → `pip install -r requirements.txt` → `func start` → both T008 curl variants, confirm identical behavior, then delete the temp directory (US3 independent test; plan.md Phase 6 mechanics)

**Checkpoint**: The environment rebuilds from tracked files alone.

---

## Phase 5: User Story 2 — Reader understands what was created and why (Priority: P2)

*Finalized after US3 so every tracked file exists to be explained — see Dependencies.*

**Goal**: Beginner-readable documentation covering every executed command and every tracked file.

**Independent Test**: Read `docs/01-scaffold-project.md` top-to-bottom with no Python/Azure background; every command and every tracked file is explained in plain language with no unexplained jargon.

### Implementation for User Story 2

- [x] T016 [P] [US2] Write `README.md` skeleton: what the tutorial teaches, prerequisites (Python 3.11 available as `python3.11`, Core Tools 4.x, macOS/Linux shell with Windows-adaptation note), the exact setup/run commands from T006–T007, an explicit statement that cloud deployment comes in a later chapter, and a cleanup note pointing forward (FR-006; constitution V; research.md D8)
- [x] T017 [P] [US2] Write `docs/01-scaffold-project.md`: explain every executed command (T001, T003, T005–T009) and every tracked file in plain language for readers with no prior Python or Azure experience; include the three edge cases evidenced in T009 and the harmless "Python 3.9 reached EOL" warning; embed the FR-009 programming-model facts (entry point `function_app.py`, decorator declarations, route `HttpExample`) (FR-007, FR-009; research.md D2/D8, Q1–Q3)
- [x] T018 [P] [US2] Update `AGENTS.md` project-layout section to describe the actual v2 scaffold (entry point `function_app.py`; no `functions/` directory yet) while keeping the future target layout visible (FR-008; plan.md Phase 5; research.md D8)
- [x] T019 [US2] Cross-check documentation completeness: compare the chapter's explained-file list against `git ls-files` so every tracked file at this stage is accounted for, and confirm every command shown in the chapter was actually executed in T001–T018 and produced the documented output (spec US2 acceptance scenarios 1–2; SC-003)

**Checkpoint**: Documentation is complete and consistent with the repository.

---

## Phase 6: Polish & Cross-Cutting Concerns (Verification Gate)

**Purpose**: Final definition-of-done gate, executed for real (maps to plan.md Phase 6; constitution I and III).

- [ ] T020 Execute quickstart.md Scenarios 1–2 from a clean copy of tracked files (fresh clone or `git archive` export), following only the README instructions: venv → `pip install -r requirements.txt` → `func start` → both curl variants return the expected 200 bodies (FR-004; SC-001, SC-004)
- [ ] T021 Execute quickstart.md Scenarios 3–4: repeat the secrets scan over tracked files (Scenario 3) and run `pip install -r requirements-dev.txt && ruff check . && ruff format --check .` with both commands exiting 0 (FR-005, SC-002; constitution III quality gate)
- [ ] T022 Final consistency sweep: confirm the tracked-file set matches the invariant in data-model.md, confirm SC-003 (every chaptered command was executed for real during this feature), stop the host with Ctrl-C, and confirm no Azure resources were created (nothing to clean up) (constitution IV; plan.md Phase 6)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — starts immediately.
- **Foundational (Phase 2)**: Depends on Phase 1 — BLOCKS all user stories (nothing runs or is explainable before the app + function exist).
- **User Story 1 (Phase 3)**: Depends on Phase 2. No dependencies on other stories.
- **User Story 3 (Phase 4)**: Depends on Phase 2 (and benefits from T006's venv). Executed **before US2's finalization**.
- **User Story 2 (Phase 5)**: Implementation tasks depend on US3's file-creating tasks (T010–T013), because the chapter must explain every tracked file (spec US2 acceptance scenario 2). Priority (P2) reflects value, not execution order; the swap is a documented hard dependency, not an oversight.
- **Polish (Phase 6)**: Depends on all user stories being complete.

### Why US3 executes before US2 (priority vs. order)

US2's acceptance criteria require the chapter to account for every tracked file,
including `.python-version`, `requirements-dev.txt`, and
`local.settings.json.example`, which US3 creates. Running US3 first means US2
writes documentation once, against the final file set. Each story's
checkpoint still validates it independently.

### Within Each User Story

- US1: install (T006) → start host (T007) → contract checks (T008) → edge-case evidence (T009)
- US3: file pins/twin (T010–T013, parallel) → hygiene verification (T014) → reproducibility dry-run (T015)
- US2: docs drafts (T016–T018, parallel) → completeness cross-check (T019)

### Parallel Opportunities

- T002 can run alongside T001 (read-only checks).
- T005 can run alongside T004 (different files; both depend only on T003).
- T010–T013 are four independent file operations — run as one batch.
- T016–T018 are three independent documents — run as one batch.
- Different user stories are otherwise sequential in this single-author tutorial repo; [P] marks file-level parallelism only.

---

## Parallel Example: User Story 3

```bash
# Launch all US3 file-creation tasks together (different files, no dependencies):
Task: "Commit .python-version containing '3.11.16'"          # T010
Task: "Pin requirements.txt to azure-functions==1.25.0"      # T011
Task: "Create requirements-dev.txt with ruff==0.16.4"        # T012
Task: "Create local.settings.json.example placeholder twin"  # T013
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL — blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: host serves the greeting end-to-end
5. This alone delivers the reader's first win (spec US1)

### Incremental Delivery

1. Setup + Foundational → project exists
2. US1 → working local function (MVP!)
3. US3 → reproducible, secret-safe environment
4. US2 → teachable documentation over the finished file set
5. Phase 6 gate → definition of done (constitution I/III)

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] labels map tasks to spec.md user stories for traceability
- No pytest tasks by design — see **Tests** note at top and research.md D7
- Commit after each task or logical group with messages describing the concept demonstrated (constitution workflow §1)
- Stop at any checkpoint to validate the story independently
- Avoid: vague tasks, same-file conflicts, cross-story dependencies without a dependency note
