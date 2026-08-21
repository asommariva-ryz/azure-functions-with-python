# Research: Configuration & Settings Chapter

**Feature**: 003-configuration-settings | **Branch**: `REQ-03-configuration-settings` | **Date**: 2026-08-21

All decisions below were resolved empirically on this machine during planning:
a throwaway probe project (copy of the committed scaffold plus a diagnostic
handler and the candidate teaching handler) was run under `func start` in a
temp directory outside the repo, the settings matrix and failure modes were
exercised with real HTTP requests and real `local.settings.json` edits, and the
probe was deleted afterwards. No NEEDS CLARIFICATION items remain.

## Empirical environment facts

| Fact | Value | How verified |
|------|-------|--------------|
| Core Tools version | `func` 4.13.0 (`4.13.0+dd0daba7…`), Function Runtime 4.1051.300 | `func --version`, host log header |
| Pinned Python | 3.11.16 via `.python-version`; probe venv built with it | `python3.11 --version` + probe venv |
| Values → environment variables | **Confirmed**: every key in `local.settings.json` `"Values"` is visible to handler code as an ordinary environment variable (`FUNCTIONS_WORKER_RUNTIME` present in R0; custom `GreetingWord=Ahoy` observed flowing to the handler in R1) | probe handler reporting `"GreetingWord" in os.environ` + value |
| Restart required for settings changes | **Confirmed**: with host running, editing `GreetingWord` from `Ahoy` to `Bounty` changed nothing after 6 s (response still `Ahoy`); after `Ctrl-C` + `func start`, response showed `Bounty`. The settings file is read at host startup only — no hot reload | probe R2 (edit-while-running vs restart) |
| Empty-string value | **Not injected**: `"GreetingWord": ""` in `Values` → `"GreetingWord" in os.environ` is `False`; `os.environ.get("GreetingWord", default)` returns the default. Present-but-empty is *not* observable in code | probe R3 |
| Invalid JSON | Host exits at startup, printing exactly: `Failed to read app settings file at '<abs-path>/local.settings.json'. Ensure it is a valid JSON file. Unexpected end of content while loading JObject. Path 'Values', line 7, position 1.` followed by `Can't determine project language from files. …` and `Worker runtime cannot be 'None'. Please set a valid runtime.` (the unreadable file cascades: runtime unknown) | probe R4 (missing closing brace), verbatim capture |
| `Values` key missing entirely | Host exits at startup with exactly: `Can't determine project language from files. Please use one of [--dotnet-isolated, --dotnet, --javascript, --typescript, --python, --powershell, --custom, --go (preview)]` then `Worker runtime cannot be 'None'. Please set a valid runtime.` (no "Failed to read" line — the JSON itself is valid) | probe R5 (`{"IsEncrypted": false}` only) |
| Connection strings naming | A `"ConnectionStrings": {"TutorialDb": "…"}` entry surfaces to code as the environment variable **`ConnectionStrings:TutorialDb`** (colon-namespaced, distinct from `Values` keys) | probe R6, handler listing matching env-var names |
| Real environment vs file precedence | A variable exported in the shell before `func start` (**wins** over the same-named `Values` entry: shell `GreetingWord=ShellValue` beat file `FileValue`) while other file keys still inject normally. Locally, actual environment variables take precedence over `local.settings.json` values | probe R7 |
| Startup listing with 3 functions | Alphabetical, one line each with full URL: `ConfiguredGreeting: http://localhost:7071/api/configured-greeting`, then `Greet: …/api/greet/{name}`, then `HttpExample: …/api/HttpExample` | final-matrix probe, host log |
| Azurite not needed | Host starts and serves all routes with `AzureWebJobsStorage: UseDevelopmentStorage=true` and no emulator running (HTTP-only app; unchanged since REQ-01) | every probe run |
| Ruff gate on candidate file | `ruff check` + `ruff format --check` pass on the exact candidate `function_app.py` with repo `ruff.toml` | ran repo-configured ruff (0.16.4) against candidate |

## Decisions

### D1 — Teaching addition: one new handler `ConfiguredGreeting` reading `GreetingWord` at request time
**Decision**: Extend `function_app.py` by exactly one new HTTP-triggered
function plus one stdlib import:

```python
import os


@app.route(route="configured-greeting", auth_level=func.AuthLevel.ANONYMOUS)
def ConfiguredGreeting(req: func.HttpRequest) -> func.HttpResponse:
    word = os.environ.get("GreetingWord", "Hello")
    return func.HttpResponse(
        f"{word}! This response came from the ConfiguredGreeting function."
    )
```

(`import os` joins the existing import block; both existing handlers stay
byte-identical per FR-003.)
**Rationale**: This ~5-line addition demonstrates every mechanism the chapter
teaches: a named setting read from the environment *at request time*
(FR-002, spec assumption), a documented default when unset (US1 scenario 3),
and behavior visibly driven by configuration rather than code (US1). The
greeting theme reuses the app's existing concept vocabulary, so the change in
output is unmistakable.
**Alternatives considered**: parameterized echo route (`setting/{name}` echoing
any requested env var — rejected: teaches a secret-leak pattern; a reader could
exfiltrate `AzureWebJobsStorage` or, deployed, real credentials); extending
`HttpExample` instead (rejected: FR-003 forbids changing its pinned responses);
reading the setting at import time (rejected: spec assumption mandates
request-time reads so restart semantics are taught honestly).

### D2 — Setting name, default, and exact response strings pinned
**Decision**: Setting name `GreetingWord` (PascalCase, matching the committed
`AzureWebJobsStorage` precedent); default `Hello`; byte-exact bodies:
- setting absent or empty → `Hello! This response came from the ConfiguredGreeting function.`
- `GreetingWord = Ahoy` → `Ahoy! This response came from the ConfiguredGreeting function.`
- fresh copy of the example twin (`CHANGE_ME`) → `CHANGE_ME! This response came from the ConfiguredGreeting function.`

All three captured verbatim from the final-matrix probe.
**Rationale**: SC-001/SC-005 require chapter, code, and live behavior to agree
byte-for-byte; pinning during planning removes ambiguity from tasks and
implementation (REQ-02 precedent D3).
**Alternatives considered**: leaving wording to implementation (rejected:
contract would be guesswork); echoing raw `name=value` pairs (rejected: less
vivid than behavior change; US1 says readers observe behavior change).

### D3 — The mechanism claim is stated as observed fact
**Decision**: The chapter teaches "`Values` entries are handed to your code as
environment variables" backed by the probe evidence above, demonstrated live in
the chapter's own exercise (change file → restart → observe).
**Rationale**: FR-005 requires the mechanism explained "grounded in observable
behavior"; constitution I/III forbid folklore. Every quoted behavior in the
chapter must have been reproduced on this branch.
**Alternatives considered**: citing documentation without local demonstration
(rejected: beginners trust what they saw run).

### D4 — Restart semantics taught explicitly ("why didn't my change apply?")
**Decision**: The chapter includes a dedicated observed-behavior moment: edit
the file while the host runs → call endpoint → nothing changed; restart → new
value appears. Explained as: the host reads the settings file once at startup.
**Rationale**: Probe R2 captured this exactly; it is the single most common
beginner confusion with app settings, and the spec assumption requires honest
restart-required semantics.
**Alternatives considered**: omitting the no-reload demonstration (rejected:
readers would assume hot reload and hit the wall unprepared).

### D5 — Empty-string edge case: document observed behavior, correcting the spec's guess
**Decision**: The chapter documents that an empty-string value behaves like an
absent setting: the default is used. Explanation given at beginner level: the
host does not hand empty-valued settings to your code as environment variables,
so `os.environ.get` falls back to its default.
**Rationale**: Spec FR-001 mandates "documenting only demonstrably running
behavior", and the spec's edge-case parenthetical ("present-but-empty") was a
hypothesis, not an observation — probe R3 disproved it. Constitution I/III
resolve this in favor of the observed result. No spec acceptance scenario
depends on the guessed behavior (US1 scenario 3 covers only removal, which
matches observation).
**Alternatives considered**: documenting "present-but-empty" as the spec
sketches (rejected: false on this toolchain; would violate FR-001).

### D6 — Invalid-JSON failure shown with the real message and the fix
**Decision**: The chapter's edge-case section shows the verbatim startup
failure (see facts table), explains the cascade in plain language (one typo →
three error lines: unreadable file → language undetectable → runtime unknown),
and shows the fix (restore valid JSON, start again).
**Rationale**: Spec edge case 2 demands the message and the fix; beginners need
the translation of each line (beginner rule in AGENTS.md).
**Alternatives considered**: paraphrasing the error (rejected: readers compare
text literally against their terminal).

### D7 — Missing-`Values` failure documented alongside
**Decision**: Documented as the second startup failure mode: valid JSON but no
`Values` object → the two-line language/runtime error, host exits. Tied to the
lesson that `FUNCTIONS_WORKER_RUNTIME` lives in `Values` and the whole file is
load-bearing, not just your own keys.
**Rationale**: Orchestrator-designated empirical question; completes the
failure-mode picture begun in D6.
**Alternatives considered**: skipping it (rejected: readers deleting "unused"
keys is a plausible accident; the message alone is cryptic without explanation).

### D8 — Connection strings: conceptual definition + one observed fact
**Decision**: The chapter defines what a connection string is (one string
carrying server/address + credentials for a service), why it lives in the same
file, and states the observed naming fact: connection-string entries surface to
code under `ConnectionStrings:<Alias>` (probe R6), separate from `Values`.
No connection string is used by this feature's code; the storage chapter will
consume one.
**Rationale**: US2 requires the concept defined in plain language as hard
preparation for storage/deployment chapters; the observed env-var naming keeps
it grounded without adding scope.
**Alternatives considered**: full working connection-string demo (rejected:
out of scope — no storage resource exists yet; YAGNI, constitution V).

### D9 — Precedence note: real environment variables win locally
**Decision**: One short advanced-note paragraph: if a variable of the same name
exists in your shell environment, it overrides the file's `Values` entry
locally (probe R7). Framed as a debugging hint ("changed the file, nothing
happened? check your shell").
**Rationale**: Directly answers the second-most-likely "why didn't my change
apply?" confusion; cheap to state, expensive to debug unaided.
**Alternatives considered**: omitting (rejected: contradicts the naive mental
model the rest of the chapter builds; honesty rule I).

### D10 — Example twin gains the demo key with placeholder `CHANGE_ME`
**Decision**: `local.settings.json.example` gains `"GreetingWord":
"CHANGE_ME"` inside `Values`. Verified: copying the twin verbatim yields a
fully working setup whose first request returns
`CHANGE_ME! This response came from the ConfiguredGreeting function.` —
instantly demonstrating that configuration flows (US3 scenario 2, zero manual
edits).
**Rationale**: FR-004 requires every key the code reads present with a
placeholder; `CHANGE_ME` is self-evidently not a real secret and doubles as a
live demonstration on first run.
**Alternatives considered**: placeholder like `"your-word-here"` (rejected:
`CHANGE_ME` is the louder, conventional signal); omitting the key (rejected:
violates FR-004).

### D11 — Verification stays manual (verification log), no pytest yet
**Decision**: Continue REQ-01/REQ-02's verification pattern: every documented
route exercised with real requests during development and recorded in
`specs/003-configuration-settings/verification-log.md` (created during
implementation). `tests/` stays empty this feature.
**Rationale**: The meaningful assertion (host injects file values as env vars)
exists only across the host boundary and is proven by the live scenario matrix;
the remaining logic is a single `os.environ.get` call whose unit test would
test Python, not Azure Functions. Constitution III accepts documented manual
smoke checks where automated tests add no value; AGENTS.md defers `tests/`
until genuinely testable logic arrives.
**Alternatives considered**: importing `function_app` in pytest with a fake
request + monkeypatched environ (deferred: adds test scaffolding ahead of the
first logic worth isolating; revisit when a chapter introduces branching logic
beyond one lookup).

### D12 — README update scope (FR-008)
**Decision**: Two minimal edits: (1) chapter-03 row in the "What this teaches
(so far)" table; (2) one added smoke-check example for
`/api/configured-greeting` showing the expected default response. Nothing else.
**Rationale**: FR-008 accuracy-only precedent from REQ-02 (D5 there); the
existing setup steps already include the `cp local.settings.json.example`
step this feature makes meaningful.
**Alternatives considered**: rewriting the run section around settings
(rejected: churn; the chapter owns the walkthrough).

### D13 — Naming and style conformance
**Decision**: Handler `ConfiguredGreeting` (PascalCase, matching
`HttpExample`/`Greet`); route `configured-greeting` (lowercase kebab,
self-descriptive, distinct from `greet/{name}`); `import os` in the stdlib
import block; no new dependencies, files, or directories.
**Rationale**: Consistency with the committed file; ruff verified on the exact
candidate; constitution V — zero new machinery.
**Alternatives considered**: route `setting/{name}` (rejected: see D1);
handler name `ReadSetting` (rejected: response self-identifies better when the
name matches the greeting concept).

## Verification-gate evidence (from planning probes)

Executed against the throwaway probe (deleted afterwards):

```
GET /api/configured-greeting  (fresh copy of example twin, CHANGE_ME)
    → 200 "CHANGE_ME! This response came from the ConfiguredGreeting function."
GET /api/configured-greeting  (GreetingWord=Ahoy)
    → 200 "Ahoy! This response came from the ConfiguredGreeting function."
GET /api/configured-greeting  (key removed)
    → 200 "Hello! This response came from the ConfiguredGreeting function."
GET /api/configured-greeting  (GreetingWord="")
    → 200 "Hello! This response came from the ConfiguredGreeting function."   [empty ⇒ default]
GET /api/HttpExample?name=Tutorial → 200 unchanged   GET /api/HttpExample → 200 unchanged
GET /api/greet/Alice               → 200 unchanged
edit file while running            → response unchanged until host restart
invalid JSON                       → host exits: "Failed to read app settings file…"
no Values key                      → host exits: "Can't determine project language…"
ConnectionStrings:TutorialDb       → visible as env var "ConnectionStrings:TutorialDb"
shell-exported GreetingWord        → overrides file value locally
```

These expectations are formalized in
[contracts/http-endpoints.md](./contracts/http-endpoints.md) and re-checked in
[quickstart.md](./quickstart.md).
