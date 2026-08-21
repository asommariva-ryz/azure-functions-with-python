# Feature Specification: [FEATURE NAME]

**Feature Branch**: `[###-feature-name]`

**Created**: [DATE]

**Status**: Draft

**Input**: User description: "$ARGUMENTS"

## Clarifications

### Session 2026-08-21

- Q: What small in-memory demo domain will the REST API operate on? → A: Task list (Option B - Task list is intuitive for beginners, has natural GET/POST operations, and avoids overcomplicating with sensitive user data)
- Q: What specific HTTP endpoints (routes, methods) should be implemented? → A: Tasks resource with GET /tasks (list) and POST /tasks (create) (Option B - Tasks align with the chosen domain and follow REST conventions beginners can grasp)
- Q: How should path parameters, query parameters, and JSON request bodies be handled? → A: Path params for resource IDs, query params for filters, JSON body for creation fields (Option A - Most flexible and follows REST conventions)
- Q: What status codes should be returned for success vs error conditions? → A: 200 for GET/list, 201 for POST/create, 400 for bad request, 404 for not found, 500 for server error (Option A - Covers full range of scenarios, aligns with REST conventions)
- Q: How will documented routes be verified during development? → A: curl each endpoint verbatim after `func start`, compare output to spec, record pass/fail in verification-log.md (Option A - Matches constitution III and V; copy-paste curl commands are beginner-friendly)

---

<!--
  IMPORTANT: User stories should be PRIORITIZED as user journeys ordered by importance.
  Each user story/journey must be INDEPENDENTLY TESTABLE - meaning if you implement just ONE of them,
  you should still have a viable MVP (Minimum Viable Product) that delivers value.

  Assign priorities (P1, P2, P3, etc.) to each story, where P1 is the most critical.
  Think of each story as a standalone slice of functionality that can be:
  - Developed independently
  - Tested independently
  - Deployed independently
  - Demonstrated to users independently
-->

### User Story 1 - Readers can start the app and hit all REST API endpoints (Priority: P1)

A reader starts the local host and sends real requests to every REST API route built so far (GET /tasks, POST /tasks), and confirms each response matches what the REST API chapter promises.

**Why this priority**: This is the fastest feedback loop a beginner has and the habit every later chapter depends on; it also guards the existing routes against silent breakage.

**Independent Test**: With no code changed, follow the chapter's checks verbatim against a freshly started host; every documented route (`GET /tasks`, `POST /tasks`) answers with the documented response.

**Acceptance Scenarios**:

1. **Given** a clean checkout with setup completed, **When** the reader starts the local host and issues each documented check, **Then** every route (`GET /tasks`, `POST /tasks`) responds exactly as documented in this chapter.
2. **Given** the host is not running, **When** the reader issues a check, **Then** the failure is recognizable and the chapter explains what the error means and how to fix it.
3. **Given** a deliberate temporary change to a handler's response text, **When** the reader re-runs the documented checks, **Then** at least one check visibly fails, demonstrating the regression-detection value of the routine.

---

### User Story 2 - Readers can run automated tests for the REST API (Priority: P2)

A reader runs the project's automated test suite and sees every existing REST API handler's behavior verified in seconds — without starting the functions host and without any network or cloud access. The chapter explains what each test asserts, how a fake request is handed directly to a handler function, and why this loop is faster than manual checking. Re-running the suite after any edit becomes the reader's reflex.

**Why this priority**: Automated tests are the constitution's preferred verification method ("where practical") and scale far better than manual checks as chapters accumulate; introducing them early establishes the habit before the API chapter multiplies the routes.

**Independent Test**: Run the test command from the README; the suite covers all REST API handlers and passes with the host stopped.

**Acceptance Scenarios**:

1. **Given** the completed feature, **When** the reader runs the test suite with the host stopped, **Then** all tests pass and the output names each tested behavior clearly enough for a beginner to map test → route.
2. **Given** each existing handler, **When** the suite runs, **Then** both the personalized path (input supplied) and the fallback path (input missing / absent setting) are asserted somewhere in the suite.
3. **Given** a deliberately broken handler (e.g., wrong status code), **When** the suite runs, **Then** at least one test fails with a readable message pointing at the broken expectation.

---

### User Story 3 - Readers can step through REST API code in an editor debugger (Priority: P3)

A reader sets a breakpoint inside a REST API handler, launches the app in debug mode from the editor with one click, triggers a request, and inspects variables as the request flows through the code. The committed debug configuration removes all setup guesswork: it targets the project's own pinned environment, so it works on a fresh clone without edits.

**Why this priority**: Debugging is the deepest learning tool but is optional for completing later chapters; it depends on the run workflow (US1) already working and is deliberately last.

**Independent Test**: On a fresh clone with setup completed, open the editor, start debugging with the provided configuration, set a breakpoint in any handler, send a request, and confirm execution pauses.

**Acceptance Scenarios**:

1. **Given** the committed debug configuration, **When** the reader starts a debug session without editing anything, **Then** the host launches under the debugger using the project's pinned environment.
2. **Given** a breakpoint set in a handler, **When** a matching request arrives during the debug session, **Then** execution pauses and the reader can inspect the request contents before continuing.
3. **Given** the debug session, **When** the reader stops debugging, **Then** no stray processes or files remain and normal `func start` still works.

---

### User Story 4 - Readers can verify the REST API with copy-paste checks (Priority: P1)

A reader performs copy-paste curl smoke checks against the running local host to verify all REST API endpoints return documented responses.

**Why this priority**: Matches the constitution's "Verify Before Done" principle and provides immediate feedback on whether the implementation is correct.

**Independent Test**: Follow the chapter's copy-paste curl checks verbatim against a freshly started host; every documented route answers with the documented response.

**Acceptance Scenarios**:

1. **Given** the completed feature, **When** the reader issues curl commands against each documented route, **Then** each returns the documented response body and status code.
2. **Given** a route is misconfigured, **When** the reader issues a curl check, **Then** the failure is recognizable (non-200 status or unexpected body).

---

### Edge Cases

<!--
  ACTION REQUIRED: The content in this section represents placeholders.
  Fill them out with the right edge cases.
-->

- What happens when [boundary condition]?
- How does system handle [error scenario]?

## Requirements *(mandatory)*

<!--
  ACTION REQUIRED: The content in this section represents placeholders.
  Fill them out with the right functional requirements.
-->

### Functional Requirements

- **FR-001**: System MUST serve a `GET /tasks` endpoint that returns a list of tasks (status 200)
- **FR-002**: System MUST serve a `POST /tasks` endpoint that creates a new task from a JSON body (status 201)
- **FR-003**: System MUST accept path parameter `{id}` for retrieving/updating a task by ID
- **FR-004**: System MUST accept query parameter `?filter=completed` for filtering tasks by completion status
- **FR-005**: System MUST return status 200 for successful GET operations
- **FR-006**: System MUST return status 201 for successful POST/create operations
- **FR-007**: System MUST return status 400 for bad request (missing or malformed input)
- **FR-008**: System MUST return status 404 for task not found (invalid ID)
- **FR-009**: System MUST return status 500 for unexpected server errors

*Example of marking unclear requirements:*

- **FR-010**: System MUST handle concurrent task creation (no specific concurrency requirements for demo - single-process `func start`)

### Key Entities

- **Task**: A simple task with attributes `id` (unique identifier), `title` (short description), `completed` (boolean status), and `created_at` (timestamp). Represents a single item in the in-memory task list.

Task attributes:
- `id`: String UUID or auto-increment integer, unique per task
- `title`: String, required, max 100 characters
- `completed`: Boolean, defaults to `false`
- `created_at`: ISO 8601 timestamp, set on creation

Relationships: Tasks exist only in memory during the running of the function app; no persistent storage.

## Success Criteria *(mandatory)*

<!--
  ACTION REQUIRED: Define measurable success criteria.
  These must be technology-agnostic and measurable.
-->

### Measurable Outcomes

- **SC-001**: A reader can run the full automated test suite in under 1 minute on a typical laptop, with the host stopped, following the chapter alone.
- **SC-002**: Every existing handler has at least one passing automated test per documented behavior path (GET /tasks list, POST /tasks create, GET /tasks/{id} by ID), and the suite passes with zero failures.
- **SC-003**: A reader can go from fresh clone to hitting a breakpoint in a handler in under 5 minutes using only the committed debug configuration and the chapter.
- **SC-004**: After the change, every previously documented route responds byte-identically to its pinned contract, proven by real requests logged in the verification log.
- **SC-005**: Lint/format gates pass on the full changed codebase; zero tracked files contain credentials.
- **SC-006**: The self-check exercise is solvable from the chapter alone; the answer key matches observed live behavior.
- **SC-007**: All documented routes (`GET /tasks`, `POST /tasks`) are served and verified by copy-paste curl checks after `func start`.

## Assumptions

- Audience is complete beginners to both Python and Azure; every non-obvious step and term is explained at or before first use (standing project decision).
- Scope: REST API chapter focuses on in-memory task domain; no database, no cloud storage, no third-party APIs (simplicity principle, constitution V).
- Data: Task domain uses an in-memory list; tasks are lost when the function app stops (ephemeral demo resource per constitution IV).
- No new runtime dependencies beyond `azure-functions==1.25.0` and `ruff==0.16.4` (constitution II compliance).
- Existing endpoint contracts (`HttpExample`, `greet/{name}`, `configured-greeting`) stay byte-identical (stability expectations carried forward from REQ-02/REQ-03).
- Verification is done via copy-paste curl commands after `func start`; no test client libraries or portal testing required for P1 verification.
- Routes are designed to not conflict with existing `HttpExample`, `greet/{name}`, and `configured-greeting` routes per contract stability expectations.
