# Quickstart: Validate the Scaffolded Project

**Feature**: 001-scaffold-project | **Date**: 2026-08-21

Runnable validation scenarios proving the feature works end-to-end. These are
the checks a implementer must execute (for real) in Phase 6 before the feature
is done, and the same steps readers will follow from the README.

## Prerequisites

- **Python 3.11** available as `python3.11` (reference version used to develop
  this tutorial: 3.11.16). Check: `python3.11 --version`.
- **Azure Functions Core Tools 4.x** (`func`). Check: `func --version`
  (reference: 4.13.0).
- A macOS/Linux-style shell; Windows readers adapt shell commands (README
  prerequisite note).
- `curl` (or any browser) for the smoke request.
- Azurite is **not** required for this feature (HTTP-only app; see
  research.md D6).

## Scenario 1 — Clean setup → running function (SC-001, SC-004)

Simulates a reader's clean checkout: copy the tracked files to a fresh
directory (or use a fresh clone) so nothing untracked leaks in.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp local.settings.json.example local.settings.json
func start
```

Expected: host logs show `Worker process started and initialized.` and a
Functions listing containing `HttpExample: http://localhost:7071/api/HttpExample`,
typically within seconds (~4 s observed).

> The `cp` step is required: without `local.settings.json` the host fails with
> "Can't determine project language" (discovered during T015).

> Note: a log line saying "Python 3.9 reached EOL" may appear even with a
> 3.11 venv — Core Tools is looking at the system `python3`, not your venv
> (research.md Q1). It is harmless here.

## Scenario 2 — HTTP contract check (FR-004)

With the host still running, in a second terminal:

```bash
curl -i "http://localhost:7071/api/HttpExample?name=Tutorial"
```

Expected (see [contracts/http-endpoint.md](./contracts/http-endpoint.md)):
HTTP **200**, body:
`Hello, Tutorial. This HTTP triggered function executed successfully.`

```bash
curl -i "http://localhost:7071/api/HttpExample"
```

Expected: HTTP **200**, body starting
`This HTTP triggered function executed successfully. Pass a name…`

Browser equivalent: open the two URLs above.

## Scenario 3 — Secrets hygiene (FR-005, SC-002)

```bash
git status --short          # local.settings.json must NOT appear
git ls-files | grep local   # only local.settings.json.example may appear
grep -rE "(AccountKey|https://[a-z0-9]+\.(blob|table|queue)\.core\.windows\.net)" \
  $(git ls-files)           # expect no real connection strings/keys
```

Expected: `local.settings.json` ignored; example twin tracked; no secret
patterns in tracked files.

## Scenario 4 — Lint/format gate (constitution III)

```bash
pip install -r requirements-dev.txt
ruff check . && ruff format --check .
```

Expected: both exit 0.

## Reproducibility check (SC-004)

Repeat Scenario 1 in a directory containing **only tracked files**
(e.g. `git clone` to a temp path, or `git archive HEAD | tar -x -C /tmp/fresh`).
The function must behave identically to Scenario 2 without consulting anything
outside the repository.

## Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| Startup error mentioning port `7071` already in use | Another process (often an earlier `func start`) holds the port | Stop that process, or `func start --port 7072` and use the new port in Scenario 2 URLs |
| Setup fails or warnings about Python version | Wrong interpreter picked up | Ensure `python3.11 --version` prints 3.11.x before creating the venv; recreate `.venv` if needed |
| Host cannot import `azure.functions` | Dependencies installed outside the venv | Activate the venv (`source .venv/bin/activate`), verify `which python` points into `.venv`, re-run `pip install -r requirements.txt` |
| "Python 3.9 reached EOL" in host logs | Core Tools probing system `python3`, not your venv | Harmless for this chapter; verify your venv with `python --version` |

Stop the host with `Ctrl-C`. There are no Azure resources to clean up in this
feature.
