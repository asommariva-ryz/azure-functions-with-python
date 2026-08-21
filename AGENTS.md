# AGENTS.md — azure-functions-with-python

Tutorial project: Azure Functions with Python, for readers new to both Python
and Azure. Single Function App that grows chapter-by-chapter. Binding rules
come from `.specify/memory/constitution.md` (v1.0.0) — read it; it supersedes
everything here in a conflict.

## Prerequisites

- Python 3.11 (pinned via `.python-version`; 3.11.16 on this machine)
- Azure Functions Core Tools `func` (4.x)
- Azure CLI `az` (only needed for the deployment chapter)
- Azurite (for storage chapters; install via `npm install -g azurite` or Docker)

## Setup (from clean checkout)

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Commands

| Purpose | Command |
|---------|---------|
| Run host locally | `func start` |
| Run tests | `pytest` |
| Lint/format | `ruff check . && ruff format --check .` |
| Create function | `func new --name <name> --template "<template>"` |
| Publish to Azure | `func azure functionapp publish <app-name>` |

Full verification = lint + tests + `func start` smoke check (HTTP request to a
local endpoint returns expected response). Deployed functions additionally get
a live smoke test before "done".

## Conventions & hard rules

- Secrets NEVER committed: `local.settings.json` and `.env` are gitignored;
  commit `local.settings.json.example` / `.env.example` instead.
- Local dev prefers emulators (Azurite) over live Azure resources.
- Every chapter must run end-to-end before it is done (constitution I, III).
- Simplicity first: no framework/abstraction without written justification.
- One requirement per feature branch (`REQ-XX-kebab-name`), merged into
  `develop` after verification passes.
- Tutorial prose lives in `docs/` as chapter markdown; README stays the
  entry point (what it teaches, prerequisites, run, cleanup).
- Beginner audience: explain every non-obvious step; no unexplained jargon.

## Project layout (target)

```
function_app.py        # entry point: app + route decorators
functions/             # function handlers (one module per chapter topic)
shared/                # small helpers reused by functions
tests/                 # pytest unit tests
docs/                  # tutorial chapters (01-...md)
local.settings.json.example
requirements.txt       # pinned dependencies
.python-version
```
