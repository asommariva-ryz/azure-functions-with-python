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

## Project layout (actual, after REQ-01 scaffold)

The v2 Python programming model keeps all handlers in the entry-point file;
`func new` appends decorated functions to `function_app.py` (no
per-function folders). Current state:

```
function_app.py        # entry point: app = func.FunctionApp() + @app.route handlers
host.json              # Functions host config (v2.0 schema, extension bundle [4.*, 5.0.0))
local.settings.json.example  # committed twin; readers copy it to gitignored local.settings.json
requirements.txt       # pinned runtime deps (azure-functions==1.25.0)
requirements-dev.txt   # pinned dev deps (ruff==0.16.4)
.python-version        # pins 3.11.16
docs/                  # tutorial chapters (01-...md)
tests/                 # empty until the first testable logic arrives
```

## Project layout (future target)

As chapters add behavior, handlers move out of `function_app.py` toward:

```
functions/             # function handlers (one module per chapter topic)
shared/                # small helpers reused by functions
```

Introduce those directories only when a second handler/helper actually
exists; update this section in the same change.
