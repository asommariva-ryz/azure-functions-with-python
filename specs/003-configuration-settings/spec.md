# Feature Specification: Configuration & Settings

**Feature Branch**: `REQ-03-configuration-settings`

**Created**: 2026-08-21

**Status**: Draft

**Input**: User description: "Configuration & settings: `local.settings.json`, environment variables, reading settings in code, committed sample config pattern."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Reader configures the app without touching code (Priority: P1)

A reader adds a setting to their local (gitignored) configuration file, restarts
the local host, and observes the running function change its behavior according
to that setting — without editing any Python code. They also see what happens
when the setting is absent: the app falls back to a documented default instead
of crashing.

**Why this priority**: This is the core skill the chapter teaches — separating
configuration from code — and it must work end-to-end before anything else in
the feature matters.

**Independent Test**: With the app running, change the setting value in the
local settings file, restart the host, call the demonstrating endpoint, and
observe the response reflect the new value; remove the setting and observe the
documented default.

**Acceptance Scenarios**:

1. **Given** the local settings file contains the demo setting with value A,
   **When** the host is started and the demonstrating endpoint is called,
   **Then** the response visibly reflects value A.
2. **Given** the same file now holds value B, **When** the host is restarted
   and the endpoint is called again, **Then** the response reflects value B.
3. **Given** the setting is removed entirely from the local settings file,
   **When** the host is started and the endpoint is called, **Then** the
   response reflects the documented default and the host does not error.

---

### User Story 2 - Reader understands the configuration model (Priority: P2)

After following the chapter, the reader can explain: what the local settings
file is for, why it is gitignored while its example twin is committed, how
settings reach the running code (as environment variables), how this maps to
cloud deployment later (app settings), and what connection strings are and why
they live in the same place.

**Why this priority**: The audience is new to both technologies; without the
mental model, the mechanics are cargo-culted. This understanding is also a
hard prerequisite for the storage chapter (connection strings) and deployment
chapter (app settings).

**Independent Test**: Read the chapter top-to-bottom; confirm every mechanism
above is explained in plain language with observed evidence, and the self-check
can be answered from the chapter alone.

**Acceptance Scenarios**:

1. **Given** the chapter document, **When** a beginner reads it top-to-bottom,
   **Then** each non-obvious term (app setting, environment variable,
   connection string) is defined at or before first use.
2. **Given** the chapter's self-check exercise, **When** a reader answers it
   using only the chapter, **Then** the answer key confirms correct answers.

---

### User Story 3 - Secrets hygiene survives the change (Priority: P3)

The repository continues to guarantee that no real secret is committed: the
example twin gains any new keys with placeholder values, the real file stays
ignored, and a scan of tracked files finds no credential-looking values.

**Why this priority**: Constitution IV makes this non-negotiable; the feature
touches exactly the files where violations would occur.

**Independent Test**: Run the secrets regression scan over tracked files after
the change; confirm only placeholder values exist in tracked files.

**Acceptance Scenarios**:

1. **Given** the completed feature, **When** the tracked-file list is inspected,
   **Then** the real local settings file is absent and the example twin is
   present with placeholders for every key the code reads.
2. **Given** the example twin, **When** compared against the structure the
   running app expects, **Then** copying it to the real filename yields a
   fully working setup with zero manual edits.

### Edge Cases

- What happens when the reader sets the demo setting to an empty string?
  Documented observed behavior (empty value treated as present-but-empty).
- What happens when the local settings file contains invalid JSON? The host
  fails at startup with a visible error; the chapter shows the message and the
  fix.
- What happens when a reader commits the real settings file despite the
  gitignore? The chapter explains gitignore only prevents *untracked* files and
  shows how to un-track an already-tracked file.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: A tutorial chapter MUST exist covering configuration and
  settings for beginners, documenting only demonstrably running behavior.
- **FR-002**: The entry point MUST gain one minimal teaching handler (or
  minimal extension of an existing handler) that reads a named setting from
  the environment at request time and returns/echoes its effective value,
  falling back to a documented default when unset.
- **FR-003**: The teaching addition MUST NOT change the responses of existing
  documented endpoints (`HttpExample`, `Greet`) as pinned by prior contracts.
- **FR-004**: The example settings twin MUST contain every key the code reads,
  with placeholder values; the real settings file MUST remain gitignored.
- **FR-005**: The chapter MUST explain the local-settings → environment
  variable mechanism and its cloud counterpart (app settings) conceptually,
  grounded in observable behavior.
- **FR-006**: The chapter MUST include a self-check exercise with an answer
  key solvable from the chapter alone.
- **FR-007**: All changed code MUST pass lint/format gates; all documented
  routes MUST be exercised with real requests during development and recorded
  in a verification log.
- **FR-008**: The README MUST stay accurate (any new route/behavior reflected
  in run/smoke-check instructions).

### Key Entities *(include if feature involves data)*

- **App setting**: a named string value supplied to the app by its host;
  locally sourced from the gitignored settings file, in the cloud from app
  configuration; surfaced to code as an environment variable.
- **Settings example twin**: committed placeholder-bearing copy of the local
  settings file structure.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A reader can change app behavior via configuration only, in
  under 5 minutes, following the chapter alone.
- **SC-002**: Zero tracked files contain real credentials (scan passes).
- **SC-003**: Every documented route/behavior exercised with a real request
  during development; results recorded in a verification log.
- **SC-004**: Lint/format gates pass on the full changed codebase.
- **SC-005**: Self-check solvable from the chapter alone; answer key matches
  live behavior.

## Assumptions

- The demo setting is read at request time (not import time) so readers can
  observe restart-required semantics honestly; the chapter explains why the
  host restart matters.
- Existing endpoints keep byte-identical contracts (stability expectations
  from REQ-02 contract carry forward).
- No cloud resources are created in this feature; cloud mapping is explained
  conceptually for the later deployment chapter.
- Python `os.environ` access with `.get()` default is the simplest compliant
  mechanism (no new dependencies).
