# Research: Python Entry Point & Programming Model Chapter

**Feature**: 002-entry-point | **Branch**: `REQ-02-entry-point` | **Date**: 2026-08-21

All decisions below were resolved empirically on this machine during planning:
a throwaway probe project (copy of the committed scaffold plus the candidate
entry-point addition) was run under `func start` in a temp directory, the
route matrix and failure modes were exercised with real HTTP requests, and the
probe was deleted afterwards. No NEEDS CLARIFICATION items remain.

## Empirical environment facts

| Fact | Value | How verified |
|------|-------|--------------|
| Core Tools version | `func` 4.13.0 (`4.13.0+dd0daba7…`) | `func --version` (unchanged since REQ-01) |
| Pinned Python | 3.11.16 via `.python-version`; probe venv built with it | `python3.11 --version` + probe venv |
| `azure-functions` | 1.25.0; `HttpRequest.route_params` exists | fresh venv install + attribute check |
| Startup listing with 2 functions | Both listed alphabetically, each with full URL incl. placeholder: `Greet: http://localhost:7071/api/greet/{name}` then `HttpExample: http://localhost:7071/api/HttpExample` | probe `func start`, host log captured |
| Per-request log names the handler | `Executing 'Functions.Greet' …` / `Executing 'Functions.HttpExample' …` | probe requests, host log |
| Route param decoding | `/api/greet/Alice%20B` → body contains `Alice B` (decoded) | probe curl |
| Missing route param | `GET /api/greet` → **404**, empty body (no handler matches) | probe curl |
| Undocumented path | `GET /api/nosuchroute` → **404**, empty body | probe curl |
| Duplicate route (edge case) | Host does **not** crash: startup log prints `The 'HttpExample' function is in error: The route specified conflicts with the route defined by function 'Duplicate'.`; only the *other* function is listed and served | probe with two functions on same route |
| Malformed declaration (edge case) | `@app.rout(...)` → startup log prints `Worker failed to index functions`, an `AttributeError: 'FunctionApp' object has no attribute 'rout'` traceback naming the exact `function_app.py` line, then `No job functions found.`; host stays up but every path returns 404 | probe with typo'd decorator |
| Ruff gate on candidate file | `ruff check` + `ruff format --check` both pass with repo `ruff.toml` | ran repo-configured ruff against candidate |

## Decisions

### D1 — Teaching addition: one new hand-written handler `Greet` with a parameterized route
**Decision**: Extend `function_app.py` by exactly one new HTTP-triggered
function, added *below* the existing `HttpExample` handler:

```python
@app.route(route="greet/{name}", auth_level=func.AuthLevel.ANONYMOUS)
def Greet(req: func.HttpRequest) -> func.HttpResponse:
    name = req.route_params.get("name")
    return func.HttpResponse(
        f"Hello, {name}! This response came from the Greet function."
    )
```

`HttpExample` stays byte-identical to its chapter-01 state.
**Rationale**: This single ~6-line addition demonstrates every concept the
chapter must teach (FR-004 minimality with maximum payoff): (a) multiple
functions hang off the one `app` object; (b) distinct routes select distinct
handlers; (c) route *parameter placeholders* (`{name}` → `req.route_params`) —
explicitly named in the spec's Route key entity; (d) the startup listing now
shows two entries, grounding US3's observation exercise; (e) it supplies the
material for US4's predict-then-verify self-check. The response body
self-identifies the answering handler, so routing becomes observable.
**Alternatives considered**: query-parameter variation only (rejected: adds no
new concept — chapter 01 already used query params); no code change at all
(rejected: US3/US4 lose their strongest demonstration; spec explicitly permits
minimal additions); second full template copy via `func new` (rejected: ~20
lines of duplicated boilerplate, violates FR-004 minimality).

### D2 — The addition is made by editing the file, not by `func new`
**Decision**: The chapter instructs readers to type the new decorator +
handler into `function_app.py` themselves.
**Rationale**: Teaches the central insight that a declared function is "just a
decorated Python function" — no CLI step is required. It also keeps the diff
minimal and reviewable. The chapter notes `func new` remains available for
scaffolding other trigger types later.
**Alternatives considered**: `func new --template "HTTP trigger"` then trim
(rejected: generates boilerplate readers must immediately delete — confusing
for beginners).

### D3 — Exact response strings pinned in the contract
**Decision**: The contract pins byte-exact bodies:
- `GET /api/greet/Alice` → 200, `Hello, Alice! This response came from the Greet function.`
- `GET /api/HttpExample?name=Tutorial` → 200, `Hello, Tutorial. This HTTP triggered function executed successfully.` (unchanged from REQ-01)
**Rationale**: SC-002/SC-005 require byte-for-byte agreement between chapter,
code, and observed behavior; pinning strings during planning removes all
ambiguity from tasks and implementation. Verified empirically (probe A).
**Alternatives considered**: leaving wording to implementation (rejected:
contract would be guesswork; REQ-01 precedent pins exact bodies).

### D4 — Host-loading explanation depth: conceptual, grounded in observable output only
**Decision**: US3's explanation covers: `func start` launches the Functions
host (local web server) which starts a Python worker process; the worker
imports `function_app.py` (the entry point), finds every decorated function,
and builds the URL→handler map; the startup `Functions:` listing is the visible
result; per-request `Executing 'Functions.<Name>'` log lines show the map being
used. No dive into dispatcher/loader internals beyond naming that they exist.
**Rationale**: Matches the spec clarification ("conceptual level only, grounded
in observable host startup output"). All quoted outputs were captured verbatim
from the probe and are reproducible on this branch.
**Alternatives considered**: explaining worker/host RPC internals (rejected:
out of scope per clarification; overwhelming for beginners).

### D5 — README update scope (FR-008)
**Decision**: Two minimal edits: (1) add the chapter-02 row to the "What this
teaches (so far)" table; (2) extend the run/smoke-check section with the greet
URL example so the README's documented routes stay accurate alongside the new
handler. Nothing else changes.
**Rationale**: FR-008 mandates accuracy-only updates when documented routes
change; the existing HttpExample instructions remain valid and untouched.
**Alternatives considered**: rewriting the README run section around both
routes (rejected: churn without benefit; chapter 02 owns the detailed
walkthrough).

### D6 — Verification mechanics (SC-002, SC-003)
**Decision**: 
- *SC-002 excerpt fidelity*: after the chapter is written, extract each fenced
  `python` block that claims to be entry-point code and diff it against the
  committed `function_app.py` regions; log results in the verification log.
- *SC-003 verification log*: record every executed request + observed response
  in `specs/002-entry-point/verification-log.md`, created during the
  implementation phases (tasks.md does not exist yet at plan time).
**Rationale**: Makes the two measurable success criteria mechanically
checkable instead of aspirational; follows REQ-01's pattern of evidence-backed
gates.
**Alternatives considered**: trusting visual inspection of excerpts (rejected:
SC-002 says "verified by diffing"); skipping the log until tasks exist
(rejected: SC-003 requires it to exist).

### D7 — Edge cases documented from observed behavior, not folklore
**Decision**: The chapter's edge-case section teaches exactly what the probes
observed:
1. *Undocumented path* → 404, empty body; the startup listing is the map of
   what exists.
2. *Port already taken* → pointer back to chapter 01 edge case 1 (no
   re-explanation), per spec.
3. *Duplicate routes* → host reports the conflict at startup
   (`The '<Name>' function is in error: The route specified conflicts…`),
   serves only the surviving function; overlapping routes are ambiguous and
   must be avoided.
4. *Malformed declaration* → `Worker failed to index functions` + Python
   traceback naming the offending line in the `func start` terminal; host stays
   up but serves nothing (404 everywhere).
**Rationale**: Spec edge cases demand consistency "with what the host
enforces"; probes B and C captured the real messages so the chapter can quote
them (beginner rule: no unexplained jargon — each message gets a plain-language
translation).
**Alternatives considered**: describing theoretical behavior without probing
(rejected: risks teaching wrong behavior; constitution I/III).

### D8 — Naming and style conformance
**Decision**: New handler named `Greet` (PascalCase, matching `HttpExample`
precedent); route lowercase kebab `greet/{name}`; module-level `logger`
reused unchanged; no new imports, dependencies, or files.
**Rationale**: Consistency with the committed file; ruff defaults (E4/E7/E9/F)
pass on the candidate (verified); constitution V — zero new machinery.
**Alternatives considered**: snake_case handler name (rejected: inconsistent
with the existing template-generated handler readers already saw in ch01).

## Verification-gate evidence (from planning probes)

Executed against the throwaway probe (deleted afterwards):

```
GET /api/HttpExample?name=Tutorial → 200 "Hello, Tutorial. This HTTP triggered function executed successfully."
GET /api/HttpExample               → 200 "This HTTP triggered function executed successfully. Pass a name in the query string or in the request body for a personalized response."
GET /api/greet/Alice               → 200 "Hello, Alice! This response came from the Greet function."
GET /api/greet/Alice%20B           → 200 "Hello, Alice B! This response came from the Greet function."
GET /api/greet                     → 404 (empty body)
GET /api/nosuchroute               → 404 (empty body)
```

These exact expectations are formalized in
[contracts/http-endpoints.md](./contracts/http-endpoints.md) and re-checked in
[quickstart.md](./quickstart.md).
