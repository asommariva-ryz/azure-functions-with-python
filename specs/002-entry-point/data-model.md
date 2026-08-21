# Data Model: Python Entry Point & Programming Model Chapter

**Feature**: 002-entry-point | **Date**: 2026-08-21

This feature introduces no persistent business data. The "entities" below are
the code/documentation artifacts this feature creates or changes, their
fields, and the validation rules the functional requirements impose on them.
Behavioral values are the exact outputs observed from Core Tools 4.13.0 (see
research.md probes).

## Entity: Function App (local)

The unit the host loads; unchanged in configuration, +1 function.

| Field | Value | Notes |
|-------|-------|-------|
| Worker runtime | `python` | Unchanged (`local.settings.json`) |
| Programming model | v2 (`function_app.py` + decorators) | Unchanged; the chapter's subject |
| Host config schema | `2.0` | `host.json`, untouched |
| Extension bundle | `Microsoft.Azure.Functions.ExtensionBundle` `[4.*, 5.0.0)` | `host.json`, untouched |
| Functions contained | exactly 2: `HttpExample`, `Greet` | Was 1; FR-004-bounded addition |

Relationships: contains 1..* HttpFunction entities (exactly 2 at this stage);
reads LocalSettingsFile at startup; each HttpFunction declares exactly one
Route.

## Entity: HttpFunction — `HttpExample` (unchanged)

| Field | Value | Validation rule |
|-------|-------|-----------------|
| Name | `HttpExample` | Must remain byte-identical to chapter-01 state (protects README/ch01 contract) |
| Trigger type | HTTP | Template-fixed |
| Route | `HttpExample` (static) | Contract endpoint 1 |
| Auth level | `anonymous` | Unchanged |
| Handler signature | `(req: func.HttpRequest) -> func.HttpResponse` | v2 model convention |
| Reads | query param `name` (fallback: JSON body) | Unchanged |

## Entity: HttpFunction — `Greet` (new)

| Field | Value | Validation rule |
|-------|-------|-----------------|
| Name | `Greet` | PascalCase to match existing handler precedent (research.md D8) |
| Trigger type | HTTP | Decorator `@app.route(...)` |
| Route | `greet/{name}` (parameterized) | One placeholder; placeholder is mandatory — `/api/greet` without it matches nothing → 404 |
| Auth level | `anonymous` | Consistent with `HttpExample`; not enforced locally |
| Handler signature | `(req: func.HttpRequest) -> func.HttpResponse` | v2 model convention |
| Reads | route param `name` via `req.route_params.get("name")` | Value is URL-decoded by the host (verified: `%20` → space) |
| Returns | 200, `Hello, {name}! This response came from the Greet function.` | Exact string pinned in contract |

State transitions: none (stateless request/response).

## Entity: Route

The chapter's central concept; a mapping entry built by the host from the
decorator.

| Field | Value | Validation rule |
|-------|-------|-----------------|
| URL path | `/api/<route>` | `/api/` prefix added by host default |
| Kinds taught | static (`HttpExample`) and parameterized (`greet/{name}`) | Both must be demonstrated live |
| Uniqueness | Two functions MUST NOT declare overlapping routes | Host reports conflict at startup and disables one (probe B); chapter states ambiguity must be avoided |
| No match | 404, empty body | Verified for both unknown paths and missing placeholders |
| Startup visibility | Each declared route appears in the `Functions:` startup listing with its full URL incl. placeholder | Grounding for US3 |

## Entity: ChapterDocument — `docs/02-entry-point.md` (new)

| Field | Requirement |
|-------|-------------|
| Audience level | Every non-obvious term defined in plain language at/before first use (FR-007) |
| Code excerpts | Byte-for-byte match with committed `function_app.py` (FR-002, SC-002; verified by diff per research.md D6) |
| Documented routes | Exactly the contract endpoints; each exercised with a real request during development (FR-003, SC-003) |
| Host-loading section | Conceptual + observable-output grounded only (FR-005, research.md D4) |
| Self-check | ≥1 predict-then-verify exercise with answer key matching live behavior (FR-010, SC-005) |
| Edge cases | The four spec edge cases, documented as observed (research.md D7) |
| Teaching-purpose log | Each entry-point addition justified in writing inside the chapter (FR-004) |

## Entity: README.md (updated, minimal)

| Section | Change | Validation rule |
|---------|--------|-----------------|
| "What this teaches (so far)" | +1 row for chapter 02 | Table stays accurate (FR-008) |
| Setup and run / smoke check | +1 example request for the greet route | Every README-documented route returns its documented response (FR-008) |

## Tracked-file invariant

Files changed/added by this feature:

```
function_app.py            # modified: + Greet handler (only addition)
docs/02-entry-point.md     # new: the chapter
README.md                  # modified: chapter row + smoke-check accuracy
specs/002-entry-point/*    # plan artifacts (+ verification-log.md during implementation)
```

Untouched by design: `host.json`, `local.settings.json.example`,
`requirements.txt`, `requirements-dev.txt`, `.python-version`, `.gitignore`,
`docs/01-scaffold-project.md`, `AGENTS.md` (its layout description remains
accurate — handlers still live in the single entry-point file). None of the
changed files may contain secrets or machine-specific absolute paths.
