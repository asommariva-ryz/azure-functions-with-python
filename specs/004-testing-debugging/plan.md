# Implementation Plan: Local Testing & Debugging (pytest + VS Code debug)

**Branch**: `REQ-04-testing-debugging` | **Date**: 2026-08-21 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/004-testing-debugging/spec.md`

## Summary

Introduce automated testing and interactive debugging to the tutorial: a
pytest suite that calls the three existing handlers as plain functions
(constructing `func.HttpRequest` objects directly — no host required),
a portable `.vscode/launch.json` for stepping through handler code in VS Code,
the pinned `pytest` dev dependency, and beginner chapter
`docs/04-testing-debugging.md`. Existing endpoint contracts stay byte-identical.

## Technical Context

**Language/Version**: Python 3.11 (.python-version 3.11.16), venv at `.venv`.

**Primary Dependencies**: `azure-functions==1.25.0` (unchanged); NEW dev-only
`pytest` (exact pin in `requirements-dev.txt`, installed with
`pip install -r requirements-dev.txt`); `ruff==0.16.4` unchanged.

**Storage**: N/A (HTTP-only app; no Azurite).

**Testing**: This feature IS the testing feature. Handlers verified callable
as plain functions: `func.HttpRequest(method, url, *, headers=None,
params=None, route_params=None, body=b"")` — `body` is a REQUIRED keyword-only
argument (probe evidence in research.md). Responses decoded via
`response.get_body().decode()`. Importing `function_app` has no side effects
beyond building the app object.

**Target Platform**: Local development machine. No cloud deployment.

**Project Type**: Single Azure Functions project + tutorial documentation.

**Constraints**: Beginner audience (every term defined); existing routes byte-
identical (FR contracts from REQ-02/03); launch.json must be portable (no
machine-specific paths); CLI-first (VS Code only for the debugging section);
no new runtime dependencies.

## Constitution Check

| Principle | Status | Evidence |
|-----------|--------|----------|
| I. Learning-First, Working Software | ✅ PASS | Tests prove behavior end-to-end at unit level; chapter documents only what runs. |
| II. Reproducible Environments | ✅ PASS | pytest exact-pinned in requirements-dev.txt; setup commands documented. |
| III. Verify Before Done | ✅ PASS | Gate now includes pytest (automated tests where practical — this requirement delivers them) plus existing smoke gates. |
| IV. Secrets & Cloud Safety | ✅ PASS | No secrets/cloud resources; ConfiguredGreeting test uses monkeypatch of os.environ, not real credentials. |
| V. Simplicity With Documented Intent | ✅ PASS | One shared request-builder helper inside tests (justified: removes 3× duplication without framework); no other abstraction. |

## Project Structure

```text
tests/
├── __init__.py           # empty; makes tests a package (consistent imports)
├── conftest.py           # shared make_request helper (the one justified abstraction)
├── test_http_example.py  # named / unnamed / JSON-body paths
├── test_greet.py         # route param path
└── test_configured_greeting.py  # default / set via monkeypatch
.vscode/
└── launch.json           # NEW: portable debug config (integrated terminal, func host start)
docs/
└── 04-testing-debugging.md  # NEW chapter
requirements-dev.txt       # MODIFIED: + pytest==<pinned>
README.md                  # MODIFIED: chapter row + "run tests" command
function_app.py            # UNTOUCHED (byte-identical)
```

## Implementation Phases

### Phase 1 — Test suite
Add pytest pin to requirements-dev.txt and install; create tests/ package:
conftest.py with `make_request(**kw)` helper; three test modules covering every
documented path of each handler (success + fallbacks). `pytest -q` green;
`ruff check . && ruff format --check .` green (ruff.toml already scopes).

### Phase 2 — Debug configuration
Create `.vscode/launch.json`: Azure Functions debug configuration running
`func host start` via integrated terminal with the extension bundle pattern
(portable: `"type": "azureFunctions"`, request launch, program wired to
workspaceFolder; verify JSON validity). Confirm existing routes still served
after changes (host smoke).

### Phase 3 — Chapter document
Write docs/04-testing-debugging.md following chapter conventions: why tests,
running pytest, reading a failure, how the tests call handlers without the
host (mechanism from research), debugging workflow in VS Code (breakpoints,
step-over), curl smoke checks recap. Excerpts byte-for-byte from committed
test files.

### Phase 4 — README accuracy
Chapter-04 row in table; add "Run tests" (`pytest`) to setup/run section.
Nothing else.

### Phase 5 — Full verification gate
Clean-copy gate: archive → venv → install runtime+dev → cp twin →
pytest green → ruff green → func start serves all three routes → excerpt
diff → secrets scan. Write verification-log.md. Kill hosts, commit.

## Complexity Tracking

> No constitution violations — table intentionally empty.
