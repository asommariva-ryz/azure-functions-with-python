# Implementation Plan: REQ-05-rest-api

**Branch**: `REQ-05-rest-api` | **Date**: 2026-08-21 | **Spec**: specs/005-req-05-rest/spec.md

**Input**: Feature specification from `/specs/005-req-05-rest/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command; its definition describes the execution workflow.

## Summary

Implement a REST API for an in-memory task list with `GET /tasks` (list), `POST /tasks` (create), `GET /tasks/{id}` (by ID), and `?filter=completed` query parameter. New endpoints must be added to `function_app.py` without breaking existing contracts (`HttpExample`, `greet/{name}`, `configured-greeting`). Verification: `func start` serves all documented routes; curl each returns documented response; ruff passes; pytest green.

## Technical Context

- **Language/Version**: Python 3.11 (pinned via `.python-version`; venv `.venv`)
- **Primary Dependencies**: `azure-functions==1.25.0`, `ruff==0.16.4`
- **Storage**: N/A (in-memory task domain per constitution IV)
- **Testing**: `pytest` (automated) + copy-paste curl smoke checks (manual, P1)
- **Target Platform**: macOS local development with Azure Functions Core Tools 4.13.0
- **Project Type**: web-service (Azure Functions Function App)
- **Performance Goals**: N/A (teaching-motivated demo; single-process `func start`)
- **Constraints**: 
  - Must not break existing contracts: `HttpExample`, `greet/{name}`, `configured-greeting`
  - `ruff.toml` excludes `docs/` directory
  - Secrets never committed; `local.settings.json` and `.env` gitignored
  - Routes designed to not conflict with existing contracts (per spec FR-009 / constitution V)
- **Scale/Scope**: One function app, ~5 HTTP endpoints (3 existing + 2 new REST API endpoints)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Learning-First, Working Software**: Code must run end-to-end via `func start`; all documented routes verified by curl
- **II. Reproducible Environments**: Python 3.11 pinned; `requirements.txt`; `func` 4.13.0; Azurite for storage
- **III. Verify Before Done**: `func start` serves all routes; curl each returns documented response; ruff passes; pytest green
- **IV. Secrets & Cloud Safety**: `local.settings.json.example` committed; `local.settings.json` gitignored; no credentials in code
- **V. Simplicity With Documented Intent**: YAGNI; every new abstraction justified; minimal code additions to `function_app.py`

**Constraints specific to this feature**:
- New endpoints must not break existing `HttpExample`, `greet/{name}`, `configured-greeting` routes
- Routes designed to not conflict with existing contracts (per spec FR-009 / constitution V)
- `ruff.toml` excludes `docs/` — lint only source code, not tutorial prose

## Project Structure

### Documentation (this feature)

```text
specs/005-req-05-rest/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
│   └── http-endpoints.md
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
azure-functions-with-python/
├── function_app.py      # entry point: app = func.FunctionApp() + @app.route handlers
├── host.json            # Functions host config (v2.0 schema, extension bundle [4.*, 5.0.0))
├── requirements.txt     # pinned runtime deps (azure-functions==1.25.0)
├── requirements-dev.txt # pinned dev deps (ruff==0.16.4)
├── .python-version      # pins 3.11.16
├── .venv/               # Python virtual environment
├── docs/                # tutorial chapters (01-...md)
├── local.settings.json.example  # committed twin; readers copy to gitignored local.settings.json
├── .env.example         # committed twin; readers copy to gitignored .env
├── azurite/             # emulators (Docker or npm-started)
├── tests/               # test files (pytest)
└── .ruff.toml           # lint config (excludes docs/)
```

**Structure Decision**: Single project (Option 1) — Azure Functions Function App with all handlers in `function_app.py`. New REST API endpoints added as decorated functions alongside existing `HttpExample`, `Greet`, `ConfiguredGreeting`. No `functions/` or `shared/` directories yet (introduced only when a second handler/helper exists, per project convention).

## Phase 0: Outline & Research

*See research.md for consolidated findings.*

### NEEDS CLARIFICATION (from Technical Context)

1. Exact `func.HttpRequest` constructor pattern for new REST endpoints (body, params)
2. How POST JSON body flows from `func.HttpRequest` to handler function
3. How path params with `route_params` work in Azure Functions v2 Python model
4. What status codes to pin in contracts/http-endpoints.md (200, 201, 400, 404, 500)

### Research Tasks

For each unknown above:
- Task: "Research {unknown} for REQ-05-rest-api REST API in Azure Functions Python"
- Investigate best practices, patterns, and code examples

## Phase 1: Design & Contracts

*Prerequisites: research.md complete*

1. **Extract entities from feature spec** → `data-model.md`:
   - Entity: Task with fields `id`, `title`, `completed`, `created_at`
   - Validation rules from requirements FR-001 through FR-009
   - State: in-memory list, ephemeral per constitution IV

2. **Define interface contracts** → `contracts/http-endpoints.md`:
   - Document all HTTP endpoints with method, route, status codes, and expected response bodies
   - Pin exact status codes and response formats for each route
   - Ensure new endpoints don't conflict with existing `HttpExample`, `greet/{name}`, `configured-greeting`

3. **Create quickstart validation guide** → `quickstart.md`:
   - Runnable validation scenarios that prove the feature works end-to-end
   - Include prerequisites, setup commands, test/run commands, and expected outcomes
   - Use links or references to contracts and data model details

**Output**: research.md, data-model.md, contracts/http-endpoints.md, quickstart.md