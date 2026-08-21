# Quickstart: Validate the Entry-Point Chapter

**Feature**: 002-entry-point | **Date**: 2026-08-21

Runnable validation scenarios proving the feature works end-to-end. These are
the checks an implementer must execute (for real) in the final phase before
the feature is done, and the same steps readers follow from chapter 02.
Expected values come from [contracts/http-endpoints.md](./contracts/http-endpoints.md)
and were captured empirically during planning (research.md).

## Prerequisites

- **Python 3.11** as `python3.11` (reference: 3.11.16). Check:
  `python3.11 --version`.
- **Azure Functions Core Tools 4.x** (`func`). Check: `func --version`
  (reference: 4.13.0).
- macOS/Linux-style shell; `curl` (or a browser).
- Azurite is **not** required (HTTP-only app, unchanged since REQ-01).

## Scenario 1 — Clean setup → host serves both routes (SC-001)

Simulate a reader's clean checkout (fresh clone, or
`git archive HEAD | tar -x -C /tmp/fresh`):

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp local.settings.json.example local.settings.json
func start
```

Expected in host output:

- `Worker process started and initialized.`
- A `Functions:` listing containing **both** entries:
  - `Greet: http://localhost:7071/api/greet/{name}`
  - `HttpExample: http://localhost:7071/api/HttpExample`

## Scenario 2 — Route matrix (FR-003, US1)

With the host running, in a second terminal run each request and compare with
the expected status + body:

| # | Request | Expected |
|---|---------|----------|
| 1 | `curl -i "http://localhost:7071/api/HttpExample?name=Tutorial"` | 200 — `Hello, Tutorial. This HTTP triggered function executed successfully.` |
| 2 | `curl -i "http://localhost:7071/api/HttpExample"` | 200 — `This HTTP triggered function executed successfully. Pass a name in the query string or in the request body for a personalized response.` |
| 3 | `curl -i "http://localhost:7071/api/greet/Alice"` | 200 — `Hello, Alice! This response came from the Greet function.` |
| 4 | `curl -i "http://localhost:7071/api/greet"` | 404 — empty body |
| 5 | `curl -i "http://localhost:7071/api/nosuchroute"` | 404 — empty body |

Also confirm the host log shows `Executing 'Functions.Greet'` for request #3
and `Executing 'Functions.HttpExample'` for #1–2 (US3's observable mapping).

## Scenario 3 — Chapter excerpt fidelity (FR-002, SC-002)

For every fenced `python` block in `docs/02-entry-point.md` that presents
entry-point code, diff it against the committed `function_app.py` region it
claims to show. Every diff must be empty. Record the result in
`specs/002-entry-point/verification-log.md`.

## Scenario 4 — Self-check answer key vs live behavior (FR-010, SC-005)

Perform each request the chapter's self-check asks the reader to make; every
observed response must match the chapter's answer key exactly.

## Scenario 5 — Lint/format gate (FR-009, SC-004)

```bash
ruff check . && ruff format --check .
```

Expected: both exit 0 (`docs/` is excluded from format checks via
`ruff.toml`; the changed `function_app.py` is not).

## Scenario 6 — Secrets hygiene (constitution IV)

```bash
git status --short   # no local.settings.json / .env entries
```

No new settings files are introduced by this feature; this is a regression
check only.

## Verification log

Record every executed check and its observed result in
`specs/002-entry-point/verification-log.md` (SC-003). The log must show one
real HTTP request per documented route/response pair from Scenarios 1–2.

## Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| Startup error mentioning port `7071` already in use | Another process holds the port | See chapter 01 edge case 1 (stop the process or `func start --port 7072`) |
| `Worker failed to index functions` + traceback naming a `function_app.py` line | Typo/mistake in the entry-point file (e.g. wrong decorator name) | Fix the named line; restart `func start` |
| Startup line `The '<Name>' function is in error: The route specified conflicts…` | Two functions declare overlapping routes | Give one function its own route; restart |
| "Python 3.9 reached EOL" log line | Core Tools probing system `python3`, not your venv | Harmless here (chapter 01 explains) |

Stop the host with `Ctrl-C`. No Azure resources exist to clean up.
