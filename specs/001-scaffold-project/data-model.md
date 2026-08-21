# Data Model: Scaffold the Azure Functions Python Project

**Feature**: 001-scaffold-project | **Date**: 2026-08-21

This feature introduces no persistent business data. The "entities" below are
the configuration/code artifacts the scaffold creates, their fields, and the
validation rules the functional requirements impose on them. Field values are
the exact outputs observed from Core Tools 4.13.0 (see research.md).

## Entity: Function App (local)

The unit of deployment; at this stage a local-only Function App.

| Field | Value | Notes |
|-------|-------|-------|
| Worker runtime | `python` | Set via `FUNCTIONS_WORKER_RUNTIME` in local settings |
| Programming model | v2 (`function_app.py` + decorators) | Recorded per FR-009 |
| Host config schema | `2.0` | `host.json` |
| Extension bundle | `Microsoft.Azure.Functions.ExtensionBundle` `[4.*, 5.0.0)` | `host.json` |
| Functions contained | exactly 1: `HttpExample` | Spec key-entity constraint |

Relationships: contains 1..* HttpFunction entities (exactly 1 at this stage);
reads LocalSettingsFile at startup.

## Entity: HttpFunction — `HttpExample`

The template HTTP-triggered function appended to `function_app.py`.

| Field | Value | Validation rule |
|-------|-------|-----------------|
| Name | `HttpExample` | Must match the name passed to `func new` |
| Trigger type | HTTP | Template-fixed |
| Route | `HttpExample` | Defaults to function name; documented in contract |
| Auth level (local) | `anonymous` | Chosen flag; not enforced by Core Tools locally |
| Methods | unrestricted (template sets none) | Only GET is documented at this stage (see contract) |
| Handler signature | `(req: func.HttpRequest) -> func.HttpResponse` | v2 model convention |

State transitions: none (stateless request/response).

## Entity: LocalSettingsFile — `local.settings.json`

Per-developer configuration consumed by the local host. **Never committed**
(FR-005).

| Field | Value | Notes |
|-------|-------|-------|
| `IsEncrypted` | `false` | Generated default |
| `Values.FUNCTIONS_WORKER_RUNTIME` | `"python"` | Required by host |
| `Values.AzureWebJobsStorage` | `"UseDevelopmentStorage=true"` | Emulator directive, not a secret (research.md D6) |

Validation rules:
- Must be gitignored at all times (SC-002).
- Committed twin `local.settings.json.example` MUST have identical structure
  with placeholder-safe values (FR-005). Currently the values are already
  placeholder-safe, so the example is byte-equivalent in structure.

## Entity: RuntimePinFile — `.python-version`

| Field | Value | Validation rule |
|-------|-------|-----------------|
| Content | `3.11.16` | Exact patch pin (FR-002, research.md D3); single line |

## Entity: DependencyManifest — `requirements.txt` / `requirements.txt.example` n/a

| File | Contents | Validation rule |
|------|----------|-----------------|
| `requirements.txt` | `azure-functions==1.25.0` (+ tool's commented OpenTelemetry block) | Every entry exact-pinned (FR-003); installable via one documented command into `.venv` |
| `requirements-dev.txt` | `ruff==0.16.4` | Exact-pinned; dev-only, justified in plan.md Phase 3 |

## Tracked-file invariant (SC-002)

At the end of this feature the tracked file set is exactly:

```
.function-app source/config: function_app.py, host.json,
  local.settings.json.example, requirements.txt, requirements-dev.txt,
  .python-version, .gitignore, .vscode/extensions.json
.docs: README.md, docs/01-scaffold-project.md, AGENTS.md
.spec-kit infra: pre-existing spec/plan artifacts
```

None may contain real secrets, connection strings, or machine-specific
absolute paths.
