# Feature Specification: Local Testing & Debugging

**Feature Branch**: `REQ-04-testing-debugging`

**Created**: 2026-08-21

**Status**: Draft

**Input**: User description: "Local testing & debugging: `func start` workflows, curl smoke checks, VS Code debug config, pytest unit tests for functions."

## Clarifications

### Session 2026-08-21

- Q: Should the test suite share one small helper for building requests, or
  should every test construct its own? → A: One minimal shared helper inside
  the test suite; no larger test framework or abstraction (recommended-option
  assumption grounded in constitution V and the REQ-05 dependency).
- Q: Must the automated tests cover fallback/negative paths or only success
  paths? → A: Every handler's documented fallback path (missing input,
  absent setting, malformed body) is asserted alongside its success path
  (determinable from User Story 2, Edge Cases, and constitution III).
- Q: Should the committed debug configuration work across operating systems
  or be tuned to this machine? → A: Portable — no machine-specific absolute
  paths; it references the project environment in a workspace-relative way,
  with per-OS notes only if genuinely required (recommended-option
  assumption).
- Q: Should the smoke checks be packaged as a runnable script or documented
  as copy-paste terminal commands? → A: Copy-paste terminal commands in the
  chapter/README; no new check scripts (determinable from repository
  precedent and constitution V).
- Q: How should the test tooling version be recorded in the project? → A: An
  exact version pin appended to the development dependency manifest,
  compatible with the project's pinned Python 3.11 runtime (determinable
  from existing manifest conventions and constitution II).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Reader smoke-checks the running app like a pro (Priority: P1)

A reader starts the app locally, sends real requests to every route built so
far, and confirms each response matches what earlier chapters promised. The
chapter turns ad-hoc poking into a repeatable routine: start the host, run a
small set of copy-paste checks, read the output, stop the host. After any code
change, the reader can re-run the same checks and immediately see whether
behavior stayed the same.

**Why this priority**: This is the fastest feedback loop a beginner has and the
habit every later chapter depends on; it also guards the existing routes
against silent breakage.

**Independent Test**: With no code changed, follow the chapter's checks
verbatim against a freshly started host; every documented route answers with
the documented response.

**Acceptance Scenarios**:

1. **Given** a clean checkout with setup completed, **When** the reader starts
   the local host and issues each documented check, **Then** every route
   (`HttpExample`, `greet/{name}`, `configured-greeting`) responds exactly as
   documented in earlier chapters.
2. **Given** the host is not running, **When** the reader issues a check,
   **Then** the failure is recognizable and the chapter explains what the
   error means and how to fix it.
3. **Given** a deliberate temporary change to a handler's response text,
   **When** the reader re-runs the documented checks, **Then** at least one
   check visibly fails, demonstrating the regression-detection value of the
   routine.

---

### User Story 2 - Reader runs fast automated tests without the host (Priority: P2)

A reader runs the project's automated test suite and sees every existing
handler's behavior verified in seconds — without starting the functions host
and without any network or cloud access. The chapter explains what each test
asserts, how a fake request is handed directly to a handler function, and why
this loop is faster than manual checking. Re-running the suite after any edit
becomes the reader's reflex.

**Why this priority**: Automated tests are the constitution's preferred
verification method ("where practical") and scale far better than manual
checks as chapters accumulate; introducing them early establishes the habit
before the API chapter multiplies the routes.

**Independent Test**: Run the test command from the README; the suite covers
all three existing handlers and passes with the host stopped.

**Acceptance Scenarios**:

1. **Given** the completed feature, **When** the reader runs the test suite
   with the host stopped, **Then** all tests pass and the output names each
   tested behavior clearly enough for a beginner to map test → route.
2. **Given** each existing handler, **When** the suite runs, **Then** both the
   personalized path (input supplied) and the fallback path (input missing /
   setting absent) are asserted somewhere in the suite.
3. **Given** a deliberately broken handler (e.g., wrong greeting word),
   **When** the suite runs, **Then** at least one test fails with a readable
   message pointing at the broken expectation.

---

### User Story 3 - Reader steps through code in an editor debugger (Priority: P3)

A reader sets a breakpoint inside a handler, launches the app in debug mode
from the editor with one click, triggers a request, and inspects variables as
the request flows through the code. The committed debug configuration removes
all setup guesswork: it targets the project's own pinned environment, so it
works on a fresh clone without edits.

**Why this priority**: Debugging is the deepest learning tool but is optional
for completing later chapters; it depends on the run workflow (US1) already
working and is deliberately last.

**Independent Test**: On a fresh clone with setup completed, open the editor,
start debugging with the provided configuration, set a breakpoint in any
handler, send a request, and confirm execution pauses.

**Acceptance Scenarios**:

1. **Given** the committed debug configuration, **When** the reader starts a
   debug session without editing anything, **Then** the host launches under
   the debugger using the project's pinned environment.
2. **Given** a breakpoint set in a handler, **When** a matching request
   arrives during the debug session, **Then** execution pauses and the reader
   can inspect the request contents before continuing.
3. **Given** the debug session, **When** the reader stops debugging, **Then**
   no stray processes or files remain and normal `func start` still works.

### Edge Cases

- What happens when a handler receives malformed JSON in the request body?
  The existing tolerant behavior (ignore body, fall back to defaults) must be
  preserved and asserted by a test.
- What happens when the demo setting is absent at test time? Tests must not
  depend on machine-specific settings; each test controls its own inputs, so
  results are identical on any machine.
- What happens when the port the host wants is already taken? The chapter
  shows the error message and the two fixes (stop the other process or use a
  different port).
- What happens when a reader runs tests while the host is running? Nothing
  conflicts: tests never bind ports or touch the host; the chapter states
  this explicitly to prevent confusion.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: A tutorial chapter MUST exist covering local testing and
  debugging for beginners, documenting only demonstrably working behavior.
- **FR-002**: The chapter MUST document a repeatable smoke-check routine:
  start the host locally, issue real requests against every documented route,
  compare against expected responses, and interpret common failures (host not
  running, port conflict). The checks are documented as copy-paste terminal
  commands, not packaged scripts.
- **FR-003**: The project MUST gain automated tests covering every existing
  HTTP handler, including both the personalized path and the fallback path of
  each handler (missing input, absent setting, malformed body), runnable
  without starting the host and without network or cloud access.
- **FR-004**: Each test MUST control its own inputs (request contents and any
  settings it depends on) so results are reproducible on any machine
  regardless of local configuration files.
- **FR-005**: A committed editor debug configuration MUST allow launching the
  local host under a debugger with breakpoints honored, targeting the
  project's pinned environment, working unmodified on a fresh clone and
  containing no machine-specific absolute paths (portable across common
  operating systems).
- **FR-006**: The test tooling MUST be declared in the project's pinned
  development dependency manifest as an exact version pin compatible with the
  pinned language runtime, so any machine can rebuild the environment
  (constitution II).
- **FR-007**: The chapter MUST explain when to reach for each technique —
  quick manual check, automated test, or debugger — with a short decision
  guide a beginner can apply.
- **FR-008**: The chapter MUST include a self-check exercise with an answer
  key solvable from the chapter alone.
- **FR-009**: Existing endpoint responses MUST remain unchanged; all
  documented routes MUST still be served and exercised with real requests
  during development, recorded in a verification log.
- **FR-010**: All quality gates MUST pass before done: lint/format checks,
  full test suite, and the smoke-check routine from FR-002; the README MUST
  reflect the new test command and debug workflow.
- **FR-011**: The test suite MAY share at most one minimal request-construction
  helper; introducing any larger test framework or abstraction MUST be
  justified in writing (constitution V).

### Key Entities *(include if feature involves data)*

Not applicable — this feature introduces no persistent data. It adds
verification artifacts (tests, debug configuration, documentation) around
existing behavior.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A reader can run the full automated test suite in under 1
  minute on a typical laptop, with the host stopped, following the chapter
  alone.
- **SC-002**: Every existing handler has at least one passing automated test
  per documented behavior path (personalized and fallback), and the suite
  passes with zero failures.
- **SC-003**: A reader can go from fresh clone to hitting a breakpoint in a
  handler in under 5 minutes using only the committed debug configuration and
  the chapter.
- **SC-004**: After the change, every previously documented route responds
  byte-identically to its pinned contract, proven by real requests logged in
  the verification log.
- **SC-005**: Lint/format gates pass on the full changed codebase; zero
  tracked files contain credentials.
- **SC-006**: The self-check exercise is solvable from the chapter alone;
  the answer key matches observed live behavior.

## Assumptions

- Audience is complete beginners to both Python and Azure; every non-obvious
  step and term is explained at or before first use (standing project
  decision).
- Concrete deliverables agreed up front: a chapter document
  (`docs/04-testing-debugging.md`), a test suite covering the three existing
  handlers (`HttpExample`, `Greet`, `ConfiguredGreeting`), a committed editor
  debug configuration (`.vscode/launch.json`), and a pinned test-runner entry
  added to `requirements-dev.txt`.
- Handlers are plain functions that accept a request object, so tests can
  construct request objects directly instead of starting the host; response
  bodies are byte-oriented and need decoding before text comparison. This
  technical fact is to be confirmed during research/planning before tasks are
  written.
- Editor usage is limited to debugging per the project's CLI-first stance;
  everything else in the chapter uses terminal commands.
- No new runtime dependencies, no cloud resources, and no storage emulator
  are needed: all current handlers are HTTP-only.
- Existing endpoint contracts stay byte-identical (stability expectations
  carried forward from REQ-02/REQ-03).
