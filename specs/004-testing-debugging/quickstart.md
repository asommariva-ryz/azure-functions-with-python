# Quickstart: Validate the Testing & Debugging Feature

**Feature**: 004-testing-debugging | **Date**: 2026-08-21

Validation scenarios proving the feature works end-to-end. These are the checks
an implementer must execute (for real) in Phase 5 before the feature is done,
and the same steps readers will follow from the README.

## Prerequisites

- Python 3.11 available as `python3.11` (reference version used to develop
  this tutorial: 3.11.16). Check: `python3.11 --version`.
- Azure Functions Core Tools 4.x (`func`). Check: `func --version`
  (reference: 4.13.0).
- pytest pinned in dev manifest (reference version recorded during planning).
- A macOS/Linux-style shell; Windows readers adapt shell commands (README
  prerequisite note).
- `pytest` installed: `pip install -r requirements-dev.txt`.
- `curl` (or any browser) for the smoke request.
- VS Code (optional, for the debugging chapter section).

## Scenario 1 — Install dev dependencies and verify pytest

```bash
pip install -r requirements-dev.txt
pytest -q
```

Expected: pytest exits 0 with no collected tests (no test files contain
`pytest.mark` or test functions yet — pytest reports 0 items collected, exit
0). This confirms the dev manifest is correct and the environment works.

> Note: pytest will later collect the new test suite in Scenario 2.

## Scenario 2 — pytest collects and runs the new test suite

```bash
pytest -q
```

Expected: pytest collects 3 test modules and runs all tests green:

```
test_http_example.py ... [33%]
test_greet.py ... [66%]
test_configured_greeting.py ... [100%]

3 passed in 0.12s
```

## Scenario 3 — Run a single test file with verbose output

```bash
pytest -q tests/test_greet.py
```

Expected: 1 passed, 0 failed.

## Scenario 4 — VS Code launch.json validity

```bash
python3 -c "import json; json.load(open('.vscode/launch.json'))"
```

Expected: JSON loads without error. The config references the workspace
python environment (`.venv`) and runs `func host start` in an integrated
terminal.

## Scenario 5 — ruff gates pass

```bash
ruff check . && ruff format --check .
```

Expected: `All checks passed!` exit 0; `28 files already formatted` exit 0.

## Scenario 6 — Secrets regression scan

```bash
git status --short
git ls-files | grep local.settings
```

Expected: only `local.settings.json.example` appears; the real file is
gitignored and not tracked. No `AccountKey=`/`core.windows.net`/machine
paths in tracked files.

## Scenario 7 — All documented routes still served via func start

```bash
(func start > /dev/null 2>&1 &) && sleep 12 && curl -s "http://localhost:7071/api/HttpExample?name=Verify" && echo && curl -s "http://localhost:7071/api/greet/Verify" && echo && curl -s "http://localhost:7071/api/configured-greeting" && pkill -f "func start"
```

Expected: all three routes return their contracted responses unchanged.

## Scenario 8 — Full verification gate from clean copy

```bash
git archive HEAD | tar -x -C <tmpdir> && cd <tmpdir> && python3.11 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt && cp local.settings.json.example local.settings.json && pytest -q && ruff check . && ruff format --check . && (func start > /dev/null 2>&1 &) && sleep 12 && curl -s "http://localhost:7071/api/HttpExample?name=Verify" && echo && curl -s "http://localhost:7071/api/greet/Verify" && echo && curl -s "http://localhost:7071/api/configured-greeting" && pkill -f "func start"
```

Expected: all gates green (pytest, ruff, all three routes served).