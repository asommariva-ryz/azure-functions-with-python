# Implementation Plan: Python Entry Point & Programming Model Chapter

**Branch**: `REQ-02-entry-point` | **Date**: 2026-08-21 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/002-entry-point/spec.md`

## Summary

Write tutorial chapter `docs/02-entry-point.md` — a plain-language, line-by-line
walkthrough of `function_app.py` (the v2-model entry point): what the app
object is, what decorators declare, how routes map URLs to handlers, and how
the host discovers and loads the app — grounded entirely in behavior readers
can observe from `func start`. To make routing demonstrable rather than
abstract, the entry point gains exactly one minimal, teaching-motivated
addition (FR-004): a second handler `Greet` with parameterized route
`greet/{name}`, whose response self-identifies the answering handler. The
chapter documents only verified behavior (every route exercised with a real
request; excerpts byte-identical to committed code), the README stays accurate
(FR-008), and the verification gate is: host serves all documented routes,
each returns its documented response, ruff lint/format pass.

## Technical Context

**Language/Version**: Python 3.11, pinned to 3.11.16 via `.python-version`
(unchanged; probe venv built with it during planning research)

**Primary Dependencies**: Azure Functions Core Tools `func` 4.13.0 (local
host); `azure-functions==1.25.0` (pinned, unchanged — `HttpRequest.route_params`
confirmed present); `ruff==0.16.4` (dev-only lint/format gate via `ruff.toml`,
which excludes `docs/`). **No new dependencies** (constitution V).

**Storage**: N/A. HTTP-only app; `AzureWebJobsStorage=UseDevelopmentStorage=true`
remains harmless without Azurite running (verified again in REQ-01 and not
altered here).

**Testing**: No automated tests are added — there is still no unit-testable
project logic beyond declarative handlers, and pytest arrives with the first
behavior-bearing requirement (REQ-01 D7 precedent). Verification is the
documented manual smoke gate in [quickstart.md](./quickstart.md): clean setup →
`func start` → five-request route matrix → excerpt-diff check → answer-key
check → ruff gates, with results logged per SC-003.

**Target Platform**: Local development machine (macOS/Linux shells; Windows
note already in README prerequisites). No cloud deployment in this feature.

**Project Type**: Single Azure Functions project + tutorial documentation
chapter.

**Performance Goals**: None (tutorial). Host ready-to-serve observed within
seconds in planning probes.

**Constraints**: Beginner audience — every non-obvious term defined at/before
first use (FR-007); chapter may document only demonstrably running behavior
with byte-exact excerpts (FR-002, SC-002); every documented route exercised
with a real request during development (FR-003, SC-003); entry-point additions
minimal and teaching-justified in writing (FR-004).

**Scale/Scope**: One Function App growing from 1 to 2 HTTP functions; one new
chapter document; two minimal README edits. Nothing else changes.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Evidence |
|-----------|--------|----------|
| I. Learning-First, Working Software | ✅ PASS | The chapter teaches from a running app: all documented routes/responses were captured empirically during planning probes and must be re-proven live before "done" (quickstart Scenarios 1–2). Code stays template-simple; concepts explained in plain language. |
| II. Reproducible Environments | ✅ PASS | No environment changes: pins (`azure-functions==1.25.0`, Python 3.11.16) and README setup steps carry over untouched; clean-checkout reproducibility is quickstart Scenario 1. |
| III. Verify Before Done | ✅ PASS | Verification gate defined (spec clarification) and mechanized in quickstart.md: host serves all documented routes, each returns its documented response, ruff passes. Manual smoke checks are the constitution-sanctioned form while no testable logic exists; SC-003 forces a written verification log. |
| IV. Secrets & Cloud Safety | ✅ PASS | No settings files touched; no cloud resources created; regression check in quickstart Scenario 6. |
| V. Simplicity With Documented Intent | ✅ PASS | Exactly one ~6-line handler added, justified in writing here (research.md D1) and required to be re-justified inside the chapter (FR-004). No frameworks, abstractions, or new files beyond the chapter itself. |

**Post-design re-check (after Phase 1)**: re-evaluated — all five principles
still PASS. Design artifacts introduce no code beyond the one planned handler;
contracts pin behavior that was empirically demonstrated on this machine; the
only deliverables are prose plus that handler. No violations to record in
Complexity Tracking.

## Project Structure

### Documentation (this feature)

```text
specs/002-entry-point/
├── plan.md                    # This file (/speckit.plan command output)
├── research.md                # Phase 0 output (/speckit.plan command)
├── data-model.md              # Phase 1 output (/speckit.plan command)
├── quickstart.md              # Phase 1 output (/speckit.plan command)
├── contracts/
│   └── http-endpoints.md      # Phase 1 output: both local HTTP contracts + error behavior
├── checklists/                # Pre-existing (spec quality checklist)
├── verification-log.md        # Created during implementation (SC-003 evidence; NOT a plan artifact)
└── tasks.md                   # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
function_app.py              # MODIFIED: existing HttpExample byte-identical + new Greet handler (the only code change)
docs/
├── 01-scaffold-project.md   # untouched
└── 02-entry-point.md        # NEW: the chapter (US1–US4, edge cases, self-check)
README.md                    # MODIFIED minimally: chapter-02 table row + greet example in run/smoke-check (FR-008)
host.json                    # untouched
local.settings.json.example  # untouched
requirements.txt             # untouched (azure-functions==1.25.0)
requirements-dev.txt         # untouched (ruff==0.16.4)
ruff.toml                    # untouched (docs/ excluded from format checks)
.python-version              # untouched (3.11.16)
AGENTS.md                    # untouched — layout description remains accurate (handlers still live in the single entry-point file)
tests/                       # still empty; automated tests arrive with the first testable-logic requirement
```

Note: the v2 programming model keeps both handlers in the single entry-point
file; the `functions/`+`shared/` target layout from AGENTS.md is still not
warranted (no reusable helper exists yet).

**Structure Decision**: Unchanged single-project layout at repository root,
per AGENTS.md and the constitution's self-contained-project rule. The feature
adds no directories.

## Implementation Phases

Discrete, ordered phases. Each phase ends verifiable; FR/SC references in
brackets. Phases are ordered so the chapter can only describe behavior that
has already been proven live (FR-002).

### Phase 1 — Extend the entry point with the teaching handler
Edit `function_app.py`: append the `Greet` handler exactly as designed
(research.md D1/D8) below the untouched `HttpExample`. Run
`ruff check . && ruff format --check .` — both must pass. [FR-004, FR-009]

### Phase 2 — Prove the behavior live and log it
Start the host (`func start`) and execute the full quickstart Scenario 1–2
matrix against the real app: startup listing shows both functions; requests 1–5
return the contracted statuses/bodies including both 404 cases; host log shows
`Executing 'Functions.<Name>'` per request. Record every request + observed
response in `specs/002-entry-point/verification-log.md`. [FR-003, US1, US3, SC-001, SC-003]

### Phase 3 — Write the chapter
Write `docs/02-entry-point.md` following chapter-01 conventions (numbered
sections, commands + verbatim outputs, "What just happened" explanations):
line-by-line walkthrough of `function_app.py` (imports, logger, `app` object,
decorator anatomy, handler signature, response construction) with every term
defined at first use; the stated teaching purpose of the `Greet` addition; the
conceptual host-loading explanation grounded in the startup listing and
per-request log lines captured in Phase 2; the four edge cases as observed
(research.md D7); at least one predict-then-verify self-check with answer key.
Every python excerpt must be copied from the committed file, never retyped.
[FR-001, FR-002, FR-005, FR-006, FR-007, FR-010, US2–US4]

### Phase 4 — Keep the README accurate
Add the chapter-02 row to the README's "What this teaches (so far)" table and
extend the run/smoke-check section with the greet URL so every README-documented
route returns its documented response. Touch nothing else. [FR-008]

### Phase 5 — Final verification gate (definition of done)
Execute quickstart.md end-to-end from a clean copy of tracked files:
Scenarios 1–2 (routes + logs), Scenario 3 (byte-for-byte excerpt diffs),
Scenario 4 (answer key vs live behavior), Scenario 5 (ruff gates), Scenario 6
(secrets regression). Append results to the verification log. All gates green
= done. [SC-001..SC-005]

## Complexity Tracking

> No constitution violations — table intentionally empty.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| (none)    |            |                                     |
