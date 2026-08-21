# Quickstart: Validate the Configuration & Settings Chapter

**Feature**: 003-configuration-settings | **Date**: 2026-08-21

Runnable validation scenarios proving the feature works end-to-end. These are
the checks an implementer must execute (for real) in the final phase before the
feature is done, and the same steps readers follow from chapter 03. Expected
values come from [contracts/http-endpoints.md](./contracts/http-endpoints.md)
and were captured empirically during planning (research.md).

## Prerequisites

- **Python 3.11** as `python3.11` (reference: 3.11.16). Check:
  `python3.11 --version`.
- **Azure Functions Core Tools 4.x** (`func`). Check: `func --version`
  (reference: 4.13.0).
- macOS/Linux-style shell; `curl` (or a browser).
- Azurite is **not** required (HTTP-only app; unchanged since REQ-01).

## Scenario 1 — Clean setup → host serves three routes (US3 scenario 2)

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
- A `Functions:` listing containing **all three** entries, alphabetical:
  - `ConfiguredGreeting: http://localhost:7071/api/configured-greeting`
  - `Greet: http://localhost:7071/api/greet/{name}`
  - `HttpExample: http://localhost:7071/api/HttpExample`

Zero manual edits after the copy — the twin is fully working (FR-004).

## Scenario 2 — Route matrix (FR-003, FR-007)

With the host running, in a second terminal run each request and compare with
the expected status + body:

| # | Request | Expected |
|---|---------|----------|
| 1 | `curl -i "http://localhost:7071/api/HttpExample?name=Tutorial"` | 200 — `Hello, Tutorial. This HTTP triggered function executed successfully.` |
| 2 | `curl -i "http://localhost:7071/api/HttpExample"` | 200 — `This HTTP triggered function executed successfully. Pass a name in the query string or in the request body for a personalized response.` |
| 3 | `curl -i "http://localhost:7071/api/greet/Alice"` | 200 — `Hello, Alice! This response came from the Greet function.` |
| 4 | `curl -i "http://localhost:7071/api/configured-greeting"` | 200 — `CHANGE_ME! This response came from the ConfiguredGreeting function.` (placeholder flows on first run) |
| 5 | `curl -i "http://localhost:7071/api/nosuchroute"` | 404 — empty body |

Requests #1–3 prove the inherited contracts stayed byte-identical (FR-003).

## Scenario 3 — Configuration change cycle (US1, SC-001)

Still with the host running:

1. Edit `local.settings.json`: set `"GreetingWord": "Ahoy"` inside `Values`.
2. Call endpoint #4 again **without restarting** → response must still show
   `CHANGE_ME` (settings are read at startup only — restart-required semantics).
3. Stop the host (`Ctrl-C`), run `func start` again.
4. Call endpoint #4 → 200 — `Ahoy! This response came from the ConfiguredGreeting function.`
5. Remove the `"GreetingWord"` line entirely, restart, call again →
   200 — `Hello! This response came from the ConfiguredGreeting function.`
   (documented default; host does not error).

## Scenario 4 — Edge cases as observed (spec edge cases)

1. **Empty string**: set `"GreetingWord": ""`, restart → endpoint returns the
   default `Hello! …` response (empty values are not injected — research.md D5).
2. **Invalid JSON**: remove the final closing brace of
   `local.settings.json`, run `func start` → startup fails immediately with
   `Failed to read app settings file at '…local.settings.json'. Ensure it is a valid JSON file.…`
   plus the two cascade lines quoted in the contract. Restore valid JSON,
   start again normally.
3. **Missing `Values` object** (optional deep check): file containing only
   `{ "IsEncrypted": false }` → startup fails with
   `Can't determine project language from files. …` /
   `Worker runtime cannot be 'None'. Please set a valid runtime.`
   Restore afterwards.

## Scenario 5 — Chapter excerpt fidelity (FR-001)

For every fenced `python` block in `docs/03-configuration.md` that presents
entry-point code, diff it against the committed `function_app.py` region it
claims to show. Every diff must be empty. Record the result in
`specs/003-configuration-settings/verification-log.md`.

## Scenario 6 — Self-check answer key vs live behavior (FR-006, SC-005)

Perform each request/edit the chapter's self-check asks the reader to make;
every observed response must match the chapter's answer key exactly.

## Scenario 7 — Lint/format gate (FR-007, SC-004)

```bash
ruff check . && ruff format --check .
```

Expected: both exit 0 (`docs/` is excluded via `ruff.toml`; the changed
`function_app.py` is not).

## Scenario 8 — Secrets hygiene (US3, FR-004, constitution IV, SC-002)

```bash
git ls-files | grep -E "local\.settings\.json$|\.env$" || echo "CLEAN"
git ls-files -z | xargs -0 grep -lEi "(password|secret|account[_ ]?key|connection string).*=.*[A-Za-z0-9+/]{16}" || echo "NO_CREDENTIALS_FOUND"
git status --short   # local.settings.json must not appear
```

Expected: the real settings file is untracked/absent from `git ls-files`; the
only credential-shaped strings in tracked files are placeholders
(`UseDevelopmentStorage=true`, `CHANGE_ME`); no `.env` tracked.

## Verification log

Record every executed check and its observed result in
`specs/003-configuration-settings/verification-log.md` (SC-003). The log must
show one real HTTP request per documented route/response pair from Scenarios
1–3, plus the edge-case observations from Scenario 4.

## Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| Startup error mentioning port `7071` already in use | Another process holds the port | See chapter 01 edge case 1 (stop the process or `func start --port 7072`) |
| `Failed to read app settings file … Ensure it is a valid JSON file.` | Typo in `local.settings.json` | Fix the JSON syntax named in the message; restart |
| `Can't determine project language…` + `Worker runtime cannot be 'None'.` | `Values` missing, or `FUNCTIONS_WORKER_RUNTIME` removed | Restore the `Values` object (copy from `local.settings.json.example`) |
| Changed the setting but the response didn't change | Host reads settings only at startup | Restart with `Ctrl-C` + `func start` |
| Changed the file but *still* nothing (after restart) | Same-named variable exported in your shell overrides the file locally | `unset GreetingWord` (or rename), restart (research.md D9) |

Stop the host with `Ctrl-C`. No Azure resources exist to clean up.
