# Implementation Plan: REQ-06 Third-Party Dependencies

**Branch**: `006-req-06-third` | **Date**: 2026-08-21 | **Spec**: specs/006-req-06-third/spec.md

**Input**: Feature specification from `/specs/006-req-06-third/spec.md`

## Summary

Add the `requests` third-party package to demonstrate real package usage inside an Azure Functions handler. The `ExternalData` function at `GET /api/external-data` makes an HTTP GET request to https://httpbin.org/get via `requests.get()`, returns JSON with source and fetched data, and gracefully handles network errors. `requirements.txt` is updated with the dependency, and `docs/06-third-party.md` + `README.md` are updated per FR-008.

## Technical Context

**Language/Version**: Python 3.11 (pinned via `.python-version`)

**Primary Dependencies**: `azure-functions==1.25.0`, `requests>=2.31.0` (pinned from PyPI)

**Storage**: N/A (no persistent storage used in this chapter)

**Testing**: `pytest` (quality gate); manual smoke test via `func start` + `curl`

**Target Platform**: Local development with Azure Functions Core Tools emulator (`func start`); no live Azure resources needed

**Project Type**: Tutorial web-service; single-function-app entry point (`function_app.py`)

**Performance Goals**: N/A (beginner tutorial); correctness and clarity take priority

**Constraints**: 
- No live Azure resources or secrets committed (constitution IV)
- Local emulators preferred over live cloud services (constitution IV)
- `local.settings.json` and `.env` are gitignored; example configs committed (constitution IV)
- Simplicity first: no framework/abstraction without written justification (constitution V)

**Scale/Scope**: Single feature branch, one function app with 5 handlers (HttpExample, Greet, ConfiguredGreeting, ListTasks, CreateTask + ExternalData)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Learning-First, Working Software**: The `ExternalData` function using `requests` is fully runnable via `func start` + `curl`. End-to-end verification is required before marking done.
- **II. Reproducible Environments**: `requirements.txt` is updated with `requests>=2.31.0`. The environment can be rebuilt from `pip install -r requirements.txt` alone.
- **III. Verify Before Done**: Verification gates must all pass: `ruff check`, `ruff format`, `pytest`, and `func start` + `curl` smoke test returning documented JSON response.
- **IV. Secrets & Cloud Safety**: No secrets committed; `local.settings.json.example` committed, real values ignored. Local dev uses Azurite-emulated storage or development emulator. No live Azure resources needed for this chapter.
- **V. Simplicity With Documented Intent**: The `ExternalData` function follows the simplest pattern: `import requests`, `requests.get()` with timeout, `try/except` for error handling, JSON response. Documented in `docs/06-third-party.md` and `README.md`.

**Constitution violations justified?**: No. All requirements are satisfied by the existing implementation and design artifacts.

## Project Structure

### Documentation (this feature)

```text
specs/006-req-06-third/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command) — research findings resolving all NEEDS CLARIFICATION
├── data-model.md        # Phase 1 output (/speckit.plan command) — entity definitions and response schema
├── quickstart.md        # Phase 1 output (/speckit.plan command) — validation run guide
├── contracts/           # Phase 1 output (/speckit.plan command) — skipped: project is purely internal
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
function_app.py        # entry point: app = func.FunctionApp() + @app.route handlers; has @app.route("external-data") handler
host.json              # Functions host config (v2.0 schema, extension bundle [4.*, 5.0.0))
local.settings.json.example  # committed twin; readers copy to gitignored local.settings.json
requirements.txt       # pinned runtime deps (azure-functions==1.25.0 + requests>=2.31.0)
requirements-dev.txt   # pinned dev deps (ruff==0.16.4)
.python-version        # pins 3.11.16
docs/                  # tutorial chapters (01-...md)
tests/                 # empty until the first testable logic arrives
```

**Structure Decision**: Single project layout (Option 1). All handlers reside in `function_app.py` per the v2 Python programming model. No refactoring to `functions/`/`shared/` directories is needed yet — that pattern is only introduced when a second handler/helper actually exists.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| — | — | — |