# Data Model: Configuration & Settings Chapter

**Feature**: 003-configuration-settings | **Date**: 2026-08-21

This feature introduces no persistent business data. The "entities" below are
the configuration surfaces and code/documentation artifacts this feature
creates or changes, their fields, and the validation rules the functional
requirements impose on them. Behavioral values are exact outputs observed from
Core Tools 4.13.0 (see research.md probes).

## Entity: App Setting *(spec key entity)*

A named string value supplied to the app by its host.

| Field | Value | Validation rule |
|-------|-------|-----------------|
| Name | `GreetingWord` (the one this feature reads) | Case-sensitive lookup via `os.environ`; PascalCase per committed precedent |
| Value | any JSON string; placeholder `CHANGE_ME` in the example twin | Empty string behaves like absent — host does not inject it (probe R3); default applies |
| Local source | `"Values"` object of gitignored `local.settings.json` | File read once at host startup; changes require restart (probe R2) |
| Cloud source | app settings on the Function App (explained conceptually only — no cloud resources this feature) | Same name, same env-var surfacing; deployment chapter owns the hands-on |
| Surfacing to code | ordinary environment variable, same name as the key | Verified: custom key observed in `os.environ` (probes R0/R1) |
| Read mechanism | `os.environ.get("GreetingWord", "Hello")` inside the handler | Request-time read (spec assumption); stdlib only |

Relationships: declared in LocalSettingsFile (`Values`) and mirrored in
SettingsExampleTwin; consumed by HttpFunction `ConfiguredGreeting`.

## Entity: Function App (local)

Unchanged in configuration, +1 function.

| Field | Value | Notes |
|-------|-------|-------|
| Worker runtime | `python` | From `Values`; its absence stops startup (probe R5) |
| Programming model | v2 (`function_app.py` + decorators) | Unchanged |
| Host config schema / bundle | `2.0` / `[4.*, 5.0.0)` | `host.json`, untouched |
| Functions contained | exactly 3: `ConfiguredGreeting`, `Greet`, `HttpExample` | Was 2; FR-002-bounded addition |

Relationships: contains 1..* HttpFunction entities (exactly 3 at this stage);
reads LocalSettingsFile at startup.

## Entity: HttpFunction — `HttpExample`, `Greet` (both unchanged)

Byte-identical to their REQ-02 state (FR-003). Contracts restated unchanged in
[contracts/http-endpoints.md](./contracts/http-endpoints.md); no field may move.

## Entity: HttpFunction — `ConfiguredGreeting` (new)

| Field | Value | Validation rule |
|-------|-------|-----------------|
| Name | `ConfiguredGreeting` | PascalCase to match existing handlers (research.md D13) |
| Trigger type | HTTP | Decorator `@app.route(...)` |
| Route | `configured-greeting` (static) | Distinct from `greet/{name}`; no placeholders |
| Auth level | `anonymous` | Consistent with existing handlers; not enforced locally |
| Handler signature | `(req: func.HttpRequest) -> func.HttpResponse` | v2 model convention |
| Reads | environment variable `GreetingWord` at request time, default `"Hello"` | The chapter's central demonstration |
| Returns | 200, `{word}! This response came from the ConfiguredGreeting function.` | Exact strings pinned in contract for default/configured/placeholder states |

State transitions: none (stateless request/response), but the *effective*
response follows the settings-file lifecycle: file edit → visible only after
host restart.

## Entity: LocalSettingsFile — `local.settings.json` (gitignored, reader-created)

| Field | Value | Validation rule |
|-------|-------|-----------------|
| `IsEncrypted` | `false` | Must stay false locally (encryption out of tutorial scope) |
| `Values` | object; must contain `FUNCTIONS_WORKER_RUNTIME: "python"`, `AzureWebJobsStorage`, and (from this feature) `GreetingWord` | Missing `Values` → host exits with language/runtime error (probe R5); missing `FUNCTIONS_WORKER_RUNTIME` likewise |
| Whole file | valid JSON | Invalid JSON → host exits with verbatim 3-line error (probe R4) |
| Git status | never tracked | `.gitignore` already covers it; un-tracking an accidentally tracked copy is taught in the chapter (spec edge case 3) |

## Entity: SettingsExampleTwin — `local.settings.json.example` (committed)

| Field | Change | Validation rule |
|-------|--------|-----------------|
| `Values.GreetingWord` | added, value `"CHANGE_ME"` | FR-004: every key the code reads present with a placeholder; copying twin → real filename yields a working setup with zero manual edits (verified: first request returns the CHANGE_ME response) |
| Existing keys | untouched | `FUNCTIONS_WORKER_RUNTIME`, `AzureWebJobsStorage` keep their values |
| Secret content | none, ever | Constitution IV; scan gate re-run each verification |

## Entity: ConnectionString entry (conceptual this feature)

| Field | Value | Validation rule |
|-------|-------|-----------------|
| Shape | alias + single connection string, under `"ConnectionStrings"` | Defined in chapter prose (US2); no entry used by this feature's code |
| Env-var name | `ConnectionStrings:<Alias>` | Observed naming (probe R6); storage chapter will consume one |

## Entity: ChapterDocument — `docs/03-configuration.md` (new)

| Field | Requirement |
|-------|-------------|
| Audience level | Every non-obvious term (app setting, environment variable, connection string) defined in plain language at/before first use (FR-005, US2 scenario 1) |
| Mechanism section | Values → env vars, grounded in the chapter's own live exercise incl. restart semantics (FR-005, research D3/D4) |
| Edge cases | Empty string ⇒ default (observed, research D5); invalid JSON ⇒ verbatim message + fix (D6); missing `Values` ⇒ verbatim message (D7); tracked-file gitignore lesson + how to un-track (spec edge case 3) |
| Cloud mapping | Conceptual app-settings paragraph only; no Azure resources created (spec assumption) |
| Self-check | ≥1 exercise solvable from the chapter alone, with answer key matching live behavior (FR-006, SC-005) |
| Code excerpts | Byte-for-byte match with committed `function_app.py` regions (verified by diff during verification) |

## Entity: README.md (updated, minimal)

| Section | Change | Validation rule |
|---------|--------|-----------------|
| "What this teaches (so far)" | +1 row for chapter 03 | Table stays accurate (FR-008) |
| Run/smoke-check section | +1 example request for `/api/configured-greeting` with expected default response | Every README-documented route returns its documented response (FR-008) |

## Tracked-file invariant

Files changed/added by this feature:

```
function_app.py                        # modified: + import os, + ConfiguredGreeting (only additions)
local.settings.json.example            # modified: + GreetingWord placeholder key
docs/03-configuration.md               # new: the chapter
README.md                              # modified: chapter row + smoke-check accuracy
specs/003-configuration-settings/*     # plan artifacts (+ verification-log.md during implementation)
```

Untouched by design: `host.json`, `requirements.txt`, `requirements-dev.txt`,
`.python-version`, `.gitignore`, `ruff.toml`, `docs/01-scaffold-project.md`,
`docs/02-entry-point.md`, `AGENTS.md`. None of the changed files may contain
secrets or machine-specific absolute paths.
