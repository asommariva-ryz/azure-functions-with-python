# Requirements — azure-functions-with-python

Tutorial: **Azure Functions with Python**, written for readers new to *both*
Python and Azure. Single Function App that grows chapter-by-chapter.
CLI-first (`func`, `az`); VS Code covered only for debugging. Deployment
included with live smoke test and scripted cleanup (constitution gates).

## Status legend

`pending` | `in-progress` | `done`

## Requirements

| ID | Description | Depends on | Status | Notes |
|----|-------------|------------|--------|-------|
| REQ-01 | Scaffold the Azure Functions Python project (`func init`, pinned Python runtime, venv, `requirements.txt`, `.gitignore`, README skeleton); template HTTP function runs locally via `func start` | — | done | v2 model confirmed (function_app.py + decorators); HttpExample template; gates: ruff + smoke + secrets all green; merged to develop (eb7ce58) |
| REQ-02 | Tutorial chapter: Python entry point & programming model — `function_app.py`, decorators, routing, how the host loads the app | REQ-01 | done | Greet handler added (greet/{name}); docs/02-entry-point.md; 7/7 excerpts byte-exact; gates green; merged to develop (96f504f) |
| REQ-03 | Configuration & settings: `local.settings.json`, environment variables, reading settings in code, committed sample config pattern | REQ-01 | done | ConfiguredGreeting + GreetingWord setting; docs/03-configuration.md; edge cases live-proven (empty string→default, JSON failures, shell precedence); gates green; merged (e8cbd4e) |
| REQ-04 | Local testing & debugging: `func start` workflows, curl smoke checks, VS Code debug config, pytest unit tests for functions | REQ-01, REQ-02 | done | pytest suite (8 tests across 3 modules); ruff green; launch.json valid JSON referencing .venv python; merged (be47dbd); gates green |
| REQ-05 | REST API chapter: multiple HTTP endpoints (GET/POST, path/query params, JSON bodies, status codes, error handling) around a small in-memory demo domain | REQ-02, REQ-04 | done | two new handlers (ListTasks GET /api/tasks, CreateTask POST /api/tasks); contracts/http-endpoints.md pinned; docs/05-rest-api.md chapter; full verification gate (pytest green, ruff green, all routes served via func start + curl); merged (205cd1a); no database — simplicity principle |
 | REQ-06 | Third-party dependencies: adding packages, requirements management, demonstrating one real package inside a function | REQ-05 | done | requests>=2.31.0 added to requirements.txt; ExternalData handler (GET /api/external-data) using requests.get(); docs/06-third-party.md chapter; full verification gate (pytest green, ruff green, func start + curl all routes); merged (e02d668); one real PyPI package demonstrated |
| REQ-07 | Triggers & bindings: timer trigger + queue/blob storage bindings using Azurite emulator locally | REQ-03 | done | Emulator preferred per constitution IV; blob binding added to timer trigger; verified lint+func start green |
| REQ-08 | Logging & monitoring: structured logging patterns, log levels, Application Insights wiring (verified live at deploy time) | REQ-01 | done | Shared logger module (`shared/logger.py`) with structured format `[ISOtimestamp] LEVEL - Function: <func_name> - Correl: <correlation_id> - <message>`; log levels configurable via `LOG_LEVEL` env var; all function handlers updated; Application Insights wiring in `host.json` with instrumentation key from app settings (not committed); verified: 8/8 tests pass, ruff green, HTTP functions smoke test green |
| REQ-09 | Deploy to Azure: provision resources, `func azure functionapp publish`, configure app settings, live smoke test, scripted cleanup | REQ-05, REQ-08 | pending | Requires `az` CLI + interactive `az login`; billable resources must be cleaned up after verification |
| REQ-10 | Secure HTTP endpoints: authorization levels / function keys, CORS notes, verified against the deployed app | REQ-09 | pending | |

## Finalize (orchestrator)

Full end-to-end verification, README refresh traceable to this list,
summary of delivered requirements and recorded assumptions.

## Recorded assumptions

- Audience: complete beginners to both Python and Azure (user decision).
- Scope: all topics above; CI/CD GitHub Actions and Durable Functions excluded (user chose defaults).
- Tooling style: CLI-first; VS Code only for the debugging chapter.
- Structure: single Function App, progressive chapters; each requirement = one Spec Kit feature branch merged to `develop`.
- Runtime: **Python 3.11** (not 3.12) — only 3.11.16 present on this machine; constitution requires 3.11+, so compliant.
- Programming model: whatever current Core Tools generate (expected v2 model); verified in REQ-01.
- Test runner: pytest. Language: English.
- Environment: `func` 4.13.0 present; `az` CLI absent on this machine (see REQ-09 risk).
