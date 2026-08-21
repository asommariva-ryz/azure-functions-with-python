# Research: REQ-04 Testing & Debugging

**Date**: 2026-08-21 | All findings probed live on this machine (repo .venv,
azure-functions 1.25.0, Python 3.11.16).

## Probe evidence

| Question | Finding | Evidence |
|----------|---------|----------|
| HttpRequest constructor | `func.HttpRequest(method, url, *, headers=None, params=None, route_params=None, body)` — `body` is REQUIRED keyword-only (bytes) | `inspect.signature` + TypeError on omission |
| Are handlers directly callable? | Yes — plain sync functions; import of `function_app` has no side effects beyond `app = func.FunctionApp()` and decorator registration | direct-call probe script |
| Greet via direct call | `Greet(HttpRequest(method="GET", url="/api/greet/Test", route_params={"name":"Test"}, body=b""))` → 200 `Hello, Test! This response came from the Greet function.` | probe run |
| ConfiguredGreeting default | Direct call with no env var → 200 `Hello! …` (default path works in tests) | probe run |
| HttpExample paths | query param (`params={"name":"Py"}`), unnamed (empty params → fallback text), JSON body (`body=json.dumps({"name":"Body"}).encode()`) all reachable; body path needs no Content-Type header for `get_json()` | probe run |
| Response body access | `response.get_body().decode()` returns str | probe run |
| pytest availability | Not installed yet (deferred by design since REQ-01); will pin exact version at implementation time | pip show |

## Decisions

### D1 — Unit tests call handlers as plain functions (no host)
**Decision**: Tests construct `func.HttpRequest` and call the handler directly;
no `func start`, no HTTP client, no worker process.
**Rationale**: Fastest possible feedback loop; the decorators were already
proven live in chapters 02–03; unit tests should isolate handler logic.
**Alternatives**: integration tests over live host (rejected for unit suite:
slow, flaky port handling; a smoke check against the host remains in the
verification gate).

### D2 — One shared request-builder helper in conftest.py
**Decision**: `make_request(**overrides)` in tests/conftest.py fills defaults
(method GET, url "/api/test", body b"") so each test states only what matters.
**Rationale**: Removes 3× duplication of required kwargs without introducing
a framework (constitution V); spec clarification Q1 chose this.
**Alternatives**: per-test full construction (rejected: noisy required-`body`
kwarg dominates every test).

### D3 — ConfiguredGreeting test uses monkeypatch, not real settings file
**Decision**: `monkeypatch.setenv("GreetingWord", "Ahoy")` for the set-path
test; absence path tested by ensuring the var is unset (`monkeypatch.delenv`).
**Rationale**: Keeps tests hermetic — no dependency on developer's local
settings file contents (which differ per machine by design).

### D4 — Debug config: azureFunctions launch type via integrated terminal
**Decision**: `.vscode/launch.json` uses `"type": "azureFunctions"`,
`"request": "launch"`, `"program": "func host start"` style integrated-terminal
config with `workspaceFolder`-relative paths only.
**Rationale**: Matches the Azure Functions VS Code extension's standard debug
experience for the v2 Python model; portable across machines (spec Q3).
Chapter frames VS Code as optional tooling (CLI-first rule).

### D5 — pytest pinned exact in requirements-dev.txt
**Decision**: Append `pytest==<installed version>` (exact pin recorded during
Phase 1 install), consistent with ruff precedent.
**Rationale**: Constitution II reproducibility; dev manifest already exists.

### D6 — Chapter teaches reading a failing test on purpose
**Decision**: Include one deliberately-broken assertion exercise (predict →
run → read failure → fix), mirroring chapter self-check style.
**Rationale**: Beginners fear red output; a guided failure normalizes it.
