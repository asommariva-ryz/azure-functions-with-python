# Implementation Plan: REQ-08 - Logging & Monitoring

**Branch**: `008-logging-monitoring` | **Date**: `2026-08-23` | **Spec**: `specs/008-logging-monitoring/spec.md`

**Input**: Feature specification from `/specs/008-logging-monitoring/spec.md`

## Summary

This feature implements structured logging with consistent formats and log levels across all Azure Functions, wires Application Insights for centralized telemetry, and ensures logs are verified live at deploy time. The implementation consists of 5 phases covering logger configuration, function handler integration, Application Insights wiring, deploy-time verification, and compliance checks.

## Technical Context

- **Language/Version**: Python 3.11
- **Primary Dependencies**: azure-functions==1.25.0, application-insights
- **Testing**: pytest
- **Target Platform**: Azure Functions runtime
- **Project Type**: serverless function app
- **Constraints**: Instrumentation key must NOT be committed to version control; log format must be consistent across all functions
- **Scale/Scope**: Single function app with multiple handlers

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- Logger must use `logging.Formatter` with structured format pattern
- Log levels must follow standard hierarchy: DEBUG < INFO < WARNING < ERROR < CRITICAL
- Application Insights instrumentation key must come from application settings, not source code
- All function handlers must use the project's configured logger

## Phase 0: Research & Baseline

- [ ] Review existing `function_app.py` logger setup (`import logging` + `logger = logging.getLogger(__name__)`)
- [ ] Research Azure Functions Python logging best practices
- [ ] Determine Application Insights logging provider integration approach
- [ ] Check `local.settings.json.example` for existing configuration patterns
- [ ] Output: `research.md` with findings and recommendations

## Phase 1: Structured Logger Configuration

- [ ] Create `shared/logger.py` module with project-wide logger configuration
- [ ] Implement structured log format: `[ISOtimestamp] LEVEL - Function: <func_name> - Correl: <correlation_id> - <message>`
- [ ] Configure log level from `LOG_LEVEL` environment variable (default: `INFO`)
- [ ] Add correlation ID middleware that propagates context across function calls
- [ ] Ensure format includes: timestamp, log level, function name, correlation ID
- [ ] Output: Updated `function_app.py` with logger import from shared module
- **Deliverables**:
  - `shared/logger.py` - configured structured logger
  - Updated `function_app.py` using shared logger

## Phase 2: Function Handler Integration

- [ ] Update all function handlers in `function_app.py` to use the project's structured logger
- [ ] Ensure each function uses appropriate log levels:
  - `DEBUG`: Debugging details during development
  - `INFO`: Function execution start/end, normal flow
  - `WARNING`: Non-critical issues, retry attempts
  - `ERROR`: Failures, exceptions
  - `CRITICAL`: System-wide failures
- [ ] Add correlation ID to all log statements
- [ ] Ensure at least 3 log levels (INFO, WARNING, ERROR) are consistently implemented
- **Deliverables**:
  - All function handlers use structured logger
  - Log output contains correlation ID
  - Consistent format across all functions

## Phase 3: Application Insights Wiring

- [ ] Configure Application Insights logging provider in `host.json`
- [ ] Add `loggingProvider` configuration with `applicationInsights` type
- [ ] Ensure instrumentation key is read from application settings (not hard-coded)
- [ ] Verify log entries are captured by Application Insights on function execution
- [ ] Test that exception stack traces and types are visible in Application Insights
- [ ] Verify correlation data propagates across related traces
- **Deliverables**:
  - `host.json` updated with Application Insights logging provider
  - Application Insights receives log entries within 5 seconds of function execution

## Phase 4: Deploy-Time Verification

- [ ] Deploy function app to Azure (or local Azurite emulator)
- [ ] Execute HTTP request to deployed function
- [ ] Verify log entries appear in Application Insights metrics explorer within 5 seconds
- [ ] Verify error exceptions include full stack trace and exception type in Application Insights
- [ ] Verify correlation IDs are visible across related traces
- [ ] Confirm instrumentation key is NOT present in any committed source code or configuration files
- **Deliverables**:
  - Live verification that logs appear in Application Insights after deployment
  - Confirmation that no AKV/secrets are committed to version control
  - `quickstart.md` with deployment verification steps

## Phase 5: Compliance & Documentation

- [ ] Verify FR-005 compliance: instrumentation key not in committed source
- [ ] Update `local.settings.json.example` (gitignored) with placeholder for instrumentation key
- [ ] Ensure `local.settings.json` is gitignored
- [ ] Run full test suite to confirm SC-001 through SC-004
- [ ] Documentation: update any relevant docs with logging patterns and AI wiring
- **Deliverables**:
  - All success criteria (SC-001 through SC-004) met
  - `local.settings.json.example` has placeholder (no real key)
  - All function handlers documented with log level usage

## Verification Commands

- Local test: `func start` then make HTTP request, check console logs
- Deploy test: `func azure functionapp publish <app-name>` then check Application Insights portal
- Lint/format: `ruff check . && ruff format --check .`