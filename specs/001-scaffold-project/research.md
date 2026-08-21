# Research: Scaffold the Azure Functions Python Project

**Feature**: 001-scaffold-project | **Branch**: `REQ-01-scaffold-project` | **Date**: 2026-08-21

All decisions below were resolved empirically on this machine during planning
(probe projects created in a temp directory, then deleted). No
NEEDS CLARIFICATION items remain.

## Empirical environment facts

| Fact | Value | How verified |
|------|-------|--------------|
| Core Tools version | `func` 4.13.0 (`4.13.0+dd0daba7…`) at `/opt/homebrew/bin/func` | `func --version` |
| Pinned Python | 3.11.16 at `/opt/homebrew/bin/python3.11`; `python3.11` also resolves to it | `--version` both |
| System `python3` on PATH | 3.9.6 (macOS bundled) — unrelated to our venv | `python3 --version` |
| `azure-functions` resolved by pip today | 1.25.0 | fresh venv + `pip install -r requirements.txt` + `pip freeze` |
| `ruff` resolved by pip today | 0.16.4 | fresh venv + install + freeze |
| Host startup (HTTP-only app, no Azurite) | Ready in ~4 s; serves requests with Azurite NOT running | probe run of `func start` |
| `func init .` vs existing `.gitignore` | Existing file left untouched (not overwritten/merged) | probe: wrote custom `.gitignore`, ran init, content unchanged |

## Decisions

### D1 — Scaffolding commands and flags
**Decision**: Scaffold at repository root with
`func init . --python --worker-runtime python`, then create the function with
`func new --name HttpExample --template "HTTP trigger" --language python
--authlevel anonymous`.
**Rationale**: FR-001 requires the official CLI workflow readers will use in
real life. Explicit flags avoid interactive prompts — empirically, omitting
them makes `func new` loop an interactive chooser that never terminates when
stdin is closed. `authlevel anonymous` keeps local curl/browser calls simple;
authorization level is not enforced by Core Tools locally anyway.
**Alternatives considered**: hand-writing all files (rejected: violates
FR-001's intent that readers learn the standard workflow); initializing in a
subdirectory (rejected: constitution wants one self-contained project root);
interactive `func new` without flags (rejected: non-reproducible, hangs
non-interactive shells).

### D2 — Programming model produced by the tooling (FR-009)
**Decision**: Record the **v2 programming model** as canonical:
- Entry point: `function_app.py`, containing `app = func.FunctionApp()`.
- Declaration style: Python decorators (`@app.route(route=…,
  auth_level=…)`) directly above the handler function.
- `func new` for the HTTP trigger **appends the handler into
  `function_app.py`**; it does not create a per-function folder or
  `function.json` (those belong to the retired v1 model).
- Generated `host.json` uses schema `"version": "2.0"` with extension bundle
  `[4.*, 5.0.0)`.
**Rationale**: Later chapters build on whatever the tool emits; capturing the
exact shape now prevents drift. Verified against actual 4.13.0 output.
**Alternatives considered**: v1 model (`HttpExample/__init__.py` +
`function.json`) — rejected: not what current Core Tools generates; Microsoft
recommends v2 for Python.

### D3 — Runtime pinning mechanism (FR-002)
**Decision**: Commit `.python-version` containing exactly `3.11.16`.
**Rationale**: Exact-patch pin gives the strongest reproducibility and matches
the development machine; pyenv-style tooling reads this file automatically.
Readers without a version manager simply need *any* Python 3.11.x — README
states the prerequisite as "Python 3.11" while the file records the exact
reference version used to develop and verify the tutorial.
**Alternatives considered**: pinning only `3.11` (weaker guarantee; two
readers could silently get different patch behavior); no pin file (violates
FR-002 and constitution II).

### D4 — Dependency pinning (FR-003)
**Decision**: `requirements.txt` pins `azure-functions==1.25.0` (keeping the
tool's commented OpenTelemetry block for later chapters). Dev tooling lives in
a separate `requirements-dev.txt` pinning `ruff==0.16.4`.
**Rationale**: The unpinned template output would drift between readers'
machines; exact pins make SC-004's reproducibility check meaningful.
Separating dev deps mirrors common practice and keeps the deployed artifact's
runtime manifest minimal.
**Alternatives considered**: ranges like `>=1.25,<2` (rejected: not pinned,
FR-003 says pinned); single mixed manifest (rejected: pollutes runtime deps
with lint tooling; simplicity still holds — one extra tiny file with written
justification in plan.md).

### D5 — Secrets hygiene mechanics (FR-005)
**Decision**: Keep the pre-existing curated root `.gitignore` (it already
ignores `local.settings.json`, `.env`, `.venv/`, Azurite data). Append
`.python_packages/` from the tool-generated ignore list. Commit
`local.settings.json.example` with identical structure and placeholder-safe
values (`AzureWebJobsStorage` stays `UseDevelopmentStorage=true`, which is an
emulator directive, not a secret).
**Rationale**: Verified empirically that `func init` does not overwrite an
existing `.gitignore`, so the curated file survives scaffolding untouched.
The example twin satisfies FR-005's "identical structure" requirement and lets
SC-002 be checked by inspecting tracked files.
**Alternatives considered**: adopting the tool's generic multi-language
`.gitignore` wholesale (rejected: loses curated entries; adds noise like C#
`bin/obj` rules to a beginner-facing repo).

### D6 — Local storage setting & Azurite
**Decision**: Keep the generated `AzureWebJobsStorage:
"UseDevelopmentStorage=true"` value unchanged.
**Rationale**: It points at the Azurite emulator (constitution IV prefers
emulators), and was empirically shown to be harmless for this feature: the
HTTP-only app starts and serves with Azurite not running. Storage chapters
will start Azurite when they actually need it.
**Alternatives considered**: removing the key (works for pure-HTTP apps but
diverges from tool output and confuses beginners comparing docs to files);
pointing at a real storage account (rejected: violates constitution IV).

### D7 — Test tooling deferral
**Decision**: Do not add pytest in this feature. Verification is the manual
smoke gate in quickstart.md.
**Rationale**: Constitution III permits "documented manual smoke checks"
where automated tests are impractical; there is zero project logic to unit
test (template code only). Installing pytest now would create a gate that
fails with exit code 5 ("no tests ran") until the next requirement adds real
logic. Deferral is recorded here and in plan.md so the decision is visible,
per constitution V.
**Alternatives considered**: adding pytest plus a trivial placeholder test
(rejected: tests nothing real; YAGNI).

### D8 — Documentation deliverables (FR-006/007/008)
**Decision**: README skeleton covers: what the tutorial teaches, prerequisites
(Python 3.11, Core Tools 4.x; Windows shell-adaptation note), setup/run
commands, explicit statement that cloud deployment comes in a later chapter,
and a cleanup note pointing forward. Chapter `docs/01-scaffold-project.md`
explains every executed command and every tracked file, including the spec's
three edge cases. AGENTS.md's project-layout section is updated to describe
the actual v2 scaffold (no `functions/` directory yet) while keeping the
future target layout visible.
**Rationale**: Direct implementation of FR-006/007/008 and the beginner-audience
rule in AGENTS.md ("explain every non-obvious step").
**Alternatives considered**: single mega-README (rejected: AGENTS.md mandates
chapter prose in `docs/` with README as entry point).

## Observed quirks worth teaching (feed into chapter)

- **Q1 — "Python 3.9 reached EOL" log line**: `func start` prints this even
  though the project venv is 3.11.16, because Core Tools probes the system
  `python3` on PATH (3.9.6 here). Harmless for this chapter; good hook for
  explaining PATH vs venv interpreters and how to verify the active one.
- **Q2 — Port already in use**: symptom is a bind/startup error mentioning
  port 7071; fix is stopping the other process or `func start --port 7072`
  (then adjust the curl URL). Matches spec edge case 1.
- **Q3 — Global installs**: if dependencies land outside the venv, the host
  may fail to import `azure.functions`; chapter shows how to confirm the
  active interpreter (`which python` inside the activated venv). Matches spec
  edge case 3.

## Verification-gate evidence (from planning probes)

Executed against a throwaway scaffold during research (deleted afterwards):

```
GET http://localhost:7071/api/HttpExample?name=Tutorial
→ 200 "Hello, Tutorial. This HTTP triggered function executed successfully."

GET http://localhost:7071/api/HttpExample
→ 200 "This HTTP triggered function executed successfully. Pass a name in the query string or in the request body for a personalized response."
```

These exact expectations are formalized in
[contracts/http-endpoint.md](./contracts/http-endpoint.md) and re-checked in
[quickstart.md](./quickstart.md).
