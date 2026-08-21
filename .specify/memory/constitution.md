<!-- Sync Impact Report
Version change: (unratified template) → 1.0.0
Modified principles:
  - [PRINCIPLE_1_NAME] → I. Learning-First, Working Software
  - [PRINCIPLE_2_NAME] → II. Reproducible Environments
  - [PRINCIPLE_3_NAME] → III. Verify Before Done
  - [PRINCIPLE_4_NAME] → IV. Secrets & Cloud Safety
  - [PRINCIPLE_5_NAME] → V. Simplicity With Documented Intent
Added sections: Technology & Environment Constraints; Development Workflow &
Quality Gates; Governance
Removed sections: none
Follow-up TODOs: none
-->

# Code Workspace Constitution

## Core Principles

### I. Learning-First, Working Software
Every project in this workspace exists to produce both understanding and working
software. Tutorial and exercise code MUST run end-to-end before it is considered
complete: a task is not done when it is written, it is done when it executes and
demonstrates the concept it teaches. Code MUST favor clarity over cleverness so a
future reader can follow each step without reverse-engineering intent.
Rationale: the primary output of this workspace is comprehension; unreadable or
non-running examples defeat that purpose.

### II. Reproducible Environments
Every project MUST declare its full toolchain so any machine can rebuild it:
pinned language runtime versions, dependency manifests (e.g. `requirements.txt`
or `pyproject.toml`), virtual-environment setup steps, and infrastructure
definitions as code (Bicep/Terraform/azd) for any persistent Azure resources.
Setup MUST be documented in the project README with exact commands. Portal-only,
click-driven resource creation MUST NOT be the sole record of infrastructure.
Rationale: tutorials decay instantly when the environment cannot be recreated.

### III. Verify Before Done
Work is complete only after verification. Each project MUST define how it is
verified and the definition MUST be executed before declaring completion:
automated tests where practical, plus documented manual smoke checks otherwise.
Deployed functions MUST be smoke-tested against the live endpoint (HTTP 200 /
expected payload) before being called done. Failures are fixed at the root
cause, never papered over.
Rationale: unverified tutorial code teaches broken patterns.

### IV. Secrets & Cloud Safety
Secrets, connection strings, and keys MUST NOT be committed to version control;
projects provide a `.env.example` and keep real `.env` files ignored by git.
Local development MUST prefer emulators (e.g. Azurite) over live cloud
resources. Live Azure resources MUST use least-privilege settings, and billable
resources created for an exercise MUST be deleted or explicitly documented as
retained once the exercise ends.
Rationale: learning environments are shared by nature; leaked credentials and
orphaned resources are the two most common and most avoidable failures.

### V. Simplicity With Documented Intent
Start with the simplest thing that demonstrates the concept (YAGNI). Extra
abstraction, frameworks, or services MUST be justified in writing within the
project README or spec. Every project MUST have a README stating: what it
teaches, prerequisites, how to run it, and how to clean it up.
Rationale: simplicity keeps tutorials approachable; documentation preserves the
reasoning behind each deviation from simple.

## Technology & Environment Constraints

- Runtime: Python 3.11+ for Azure Functions work; version pinned per project
  (`.python-version`, venv, and manifest).
- Azure tooling: Azure Functions Core Tools (`func`) and Azure CLI (`az`) are
  the standard interfaces; `azd` preferred when provisioning repeatable stacks.
- Infrastructure: persistent resources defined as code; ephemeral demo
  resources acceptable only when teardown is scripted or documented.
- Layout: one directory per tutorial/project, kebab-case naming (e.g.
  `azure-functions-with-python/`), self-contained with its own environment.
- Configuration: environment variables over hard-coded values; sample config
  committed, real values never committed.

## Development Workflow & Quality Gates

1. One topic per directory/branch; small, incremental commits with messages
   that describe the concept being demonstrated.
2. Feature work follows the Spec Kit flow: `/speckit.specify` → `/speckit.plan`
   → `/speckit.tasks` → implementation, so intent is captured before code.
3. Quality gates before completion (all MUST pass):
   - Code runs locally from a clean checkout using only README instructions.
   - Lint/format checks pass for the project's configured tooling.
   - Tests pass, or documented manual verification steps were executed.
   - README reflects the current state (setup, run, cleanup).
4. Deployment gate: a deployed function is verified with a live request before
   the exercise is marked complete; cleanup (resource deletion) follows
   immediately unless retention is documented.

## Governance

This constitution supersedes all other practices in this workspace. Any conflict
between habit, convenience, or external tutorial material and this document is
resolved in favor of this document.

- Amendments: any change MUST be documented in this file, dated, and versioned
  per semantic versioning — MAJOR for principle removals or incompatible
  redefinitions, MINOR for new principles or materially expanded guidance,
  PATCH for clarifications and non-semantic refinements.
- Compliance review: all PRs and reviews MUST verify compliance with these
  principles; added complexity MUST be justified per Principle V.
- Exceptions: a project MAY deviate only with a written justification in its own
  README or spec; undeclared deviations are defects.
- Runtime development guidance lives in agent guidance files (e.g. `AGENTS.md`);
  those files MUST stay consistent with this constitution.

**Version**: 1.0.0 | **Ratified**: 2026-08-21 | **Last Amended**: 2026-08-21
