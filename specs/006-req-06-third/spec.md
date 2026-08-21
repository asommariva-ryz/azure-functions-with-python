# Feature Specification: REQ-06 Third-Party Dependencies

**Feature Branch**: `006-req-06-third`

**Created**: 2026-08-21

**Status**: Draft

**Input**: User description: "REQ-06: Third-party dependencies: adding packages, requirements management, demonstrating one real package inside a function"

## User Scenarios & Testing *(mandatory)*

<!--
  IMPORTANT: User stories should be PRIORITIZED as user journeys ordered by importance.
  Each user story/journey must be INDEPENDENTLY TESTABLE - meaning if you implement just ONE of them,
  you should still have a viable MVP (Minimum Viable Product) that delivers value.

  Assign priorities (P1, P2, P3, etc.) to each story, where P1 is the most critical.
  Think of each story as a standalone slice of functionality that can:
  - Developed independently
  - Tested independently
  - Deployed independently
  - Demonstrated to users independently
-->

### User Story 1 - Demonstrate third-party package in a function (Priority: P1)

[As a] beginner Python developer learning Azure Functions
[I want to] see a real third-party package (`requests`) used inside a function handler
[So that I] understand how to add and use external dependencies in Azure Functions

**Why this priority**: This is the core learning objective of REQ-06 - demonstrating one real third-party package inside a function, which is the feature's primary goal. Without this, the requirement is not met.

**Independent Test**: The function can be fully tested by starting the Functions host (`func start`) and calling the new route with `curl`. The response should include JSON data demonstrating the `requests` package was used. The `ruff` linter should pass with the new import, and `pytest` should green if any tests are added for this function.

**Acceptance Scenarios**:

1. **Given** the Functions host is running locally, **When** a GET request is made to `/api/external-data`, **Then** the response should be a JSON payload indicating the `requests` package was used, with HTTP status 200.

2. **Given** the Functions host is running locally, **When** a GET request is made to `/api/external-data` without the `requests` package installed, **Then** the host should fail to start (or the function should raise an import error), demonstrating the dependency is required.

3. **Given** `requirements.txt` is updated with the `requests` package, **When** `pip install -r requirements.txt` is run, **Then** the package should install successfully from PyPI.

---

### User Story 2 - Update requirements.txt with the new third-party dependency (Priority: P2)

[As a] reader following the tutorial chapter
[I want to] have `requirements.txt` updated with the `requests` package
[So that] I can install all dependencies with `pip install -r requirements.txt`

**Why this priority**: REQ-06 explicitly requires "requirements.txt must be updated with the new dep." This ensures the environment is reproducible and beginners can recreate the exact same environment.

**Independent Test**: Run `pip install -r requirements.txt` and verify `requests` is installed. Verify `func start` works after installation.

**Acceptance Scenarios**:

1. **Given** the current `requirements.txt` only has `azure-functions==1.25.0`, **When** `requests>=2.31.0` is added to the file, **Then** running `pip install -r requirements.txt` should install both `azure-functions` and `requests` from PyPI.

2. **Given** a clean virtual environment, **When** `func start` is run, **Then** the host should start successfully with the new dependency present.

---

### User Story 3 - Update README per FR-008 (Priority: P3)

[As a] reader of the tutorial
[I want to] have the README updated to document the new third-party dependency and chapter
[So that] I can understand how to set up and run the new feature

**Why this priority**: The requirement states "README must be updated per FR-008." This ensures the tutorial's entry point stays current with all chapters and their requirements.

**Independent Test**: The README should reference the new `06-third-party` chapter, document the `requests` dependency, and the setup instructions should work end-to-end.

**Acceptance Scenarios**:

1. **Given** the current README does not mention the `requests` package or chapter 06, **When** the README is updated per FR-008, **Then** it should include the `06-third-party` chapter in the "What you learn" table, document the `requests` dependency in the setup section, and include a usage example for the new `/api/external-data` route.

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-004**: System MUST add one real third-party package (`requests`) inside a function handler in `function_app.py`
- **FR-005**: System MUST update `requirements.txt` with the new third-party dependency
- **FR-006**: System MUST update `docs/06-third-party.md` chapter documenting the new package and function
- **FR-007**: System MUST update `README.md` per FR-008 to document the new chapter and dependency
- **FR-008**: System MUST ensure the new function using the third-party package is served by real requests during development and recorded in verification log

### Key Entities

- **`requests`**: A third-party Python package installable via pip from PyPI, used for making HTTP requests. Demonstrated inside an Azure Functions handler function.
- **`external-data`**: The route name for the new function that demonstrates the `requests` package functionality.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The new function using the `requests` package is served by `func start` and returns a documented HTTP response via `curl`
- **SC-002**: `ruff` linting passes across the entire project including the new import and function
- **SC-003**: `pytest` green — all existing tests pass without regression
- **SC-004**: `requirements.txt` is updated with the `requests` package and the file is syntactically valid
- **SC-005**: `docs/06-third-party.md` chapter exists and matches the code (the documented function response matches the actual function output)
- **SC-006**: `README.md` is updated per FR-008 and references the new chapter and dependency

## Assumptions

- **Audience**: Complete beginners to both Python and Azure; every non-obvious concept is explained in plain language
- **Package choice**: `requests` is selected because it is the most universally recognized Python package for making HTTP requests, easy to install via pip from PyPI, and its functionality (making GET requests) is intuitive to demonstrate in an Azure Function
- **Route name**: `external-data` is chosen as a clear, descriptive name that communicates the function fetches external data using `requests`
- **Response format**: JSON is the most structured and verifiable response format for demonstrating the package's capability
- **Environment**: Python 3.11+ with venv, as pinned in `.python-version` and project setup
- **Verification**: `func start` + `curl` smoke test, `ruff` lint, and `pytest` green are the verification gates
- **No live Azure resources**: Local development uses the Functions Core Tools emulator; no Azure account or Azurite is needed for this chapter