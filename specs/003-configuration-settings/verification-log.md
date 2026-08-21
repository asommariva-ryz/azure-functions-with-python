# Verification Log — REQ-03 Configuration & Settings

**Date**: 2026-08-21 | **Branch**: `REQ-03-configuration-settings`

Every documented behavior was exercised with a real request against the real
host (SC-003). Evidence below captured by the implementer during phases 1–2
and re-captured by the orchestrator's final gate in a clean copy
(`git archive HEAD` → fresh venv → zero-manual-edit twin copy).

## Phase 1–2 evidence (working copy)

- Startup listing: three functions, alphabetical — `ConfiguredGreeting`,
  `Greet`, `HttpExample`, each with full URL.
- Route matrix: `HttpExample?name=…` and no-name bodies byte-identical to the
  REQ-02 contract; `Greet/{name}` unchanged; `GET /api/configured-greeting`
  with twin value returned `CHANGE_ME! This response came from the
  ConfiguredGreeting function.`
- Restart semantics (D4): edit while running → no change; restart → new value.
- Empty string (D5): `"GreetingWord": ""` → default `Hello! …` response.
- Invalid JSON (D6): verbatim 3-line startup cascade captured
  (`Failed to read app settings file …` → language → runtime), restored after.
- Missing `Values` (D7): verbatim 2-line startup failure captured, restored.
- Shell precedence (D9): `GreetingWord=ShellValue func start` beat the file
  value.

## Final gate (clean copy) — all green

| Check | Result |
|-------|--------|
| Scenario 1 — clean setup, 3 routes listed + served | ✅ |
| Scenario 2 — route matrix byte-exact (incl. `CHANGE_ME`) | ✅ |
| Scenario 3 — change cycle: file→`Ahoy`, restart → `Ahoy! …` | ✅ |
| Scenario 4.1 — empty string → default `Hello! …` | ✅ |
| D9 — shell precedence: `ShellVal! …` wins over file | ✅ |
| Scenario 5 — excerpt fidelity: 2/2 python blocks byte-exact vs `function_app.py` | ✅ |
| Scenario 6 — answer key Q1 live: `GREETINGWORD=Caps` set, code reads `GreetingWord` → default `Hello! …` (case-sensitive lookup proven) | ✅ |
| Scenario 7 — `ruff check .` + `ruff format --check .` | ✅ pass |
| Scenario 8 — secrets scan: only `local.settings.json.example` tracked; sole pattern hit is chapter's `Server=...;Password=...` placeholder illustration | ✅ |

Hosts killed after every run; port 7071 verified free at close.
