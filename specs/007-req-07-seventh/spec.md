# Feature Specification: Triggers & Bindings — Timer Trigger + Queue/Blob Storage

**Feature Branch**: `REQ-07-triggers-bindings`

**Created**: 2026-08-22

**Status**: Draft

**Input**: User description: "REQ-07: Triggers & bindings: timer trigger + queue/blob storage bindings using Azurite emulator locally"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Reader sees the timer trigger fire and place a message on the queue (Priority: P1)

A reader starts the local Functions host with Azurite emulator running and waits for the timer trigger to fire (every 5 minutes per the schedule). When it fires, a message is placed on the `outgoing` queue. The reader can verify the message appears in the queue using Azurite tools or the Functions host logs.

**Why this priority**: This is the core behavior the chapter teaches — timer-triggered execution with queue output binding. It must work end-to-end before anything else in the feature matters.

**Independent Test**: Start the local host with Azurite, wait for the timer to fire (or trigger it manually), then check that a message appears on the `outgoing` queue in Azurite.

**Acceptance Scenarios**:

1. **Given** the local Functions host is running with the timer trigger configured, **When** the timer fires (or is invoked manually), **Then** a message is placed on the `outgoing` queue visible in Azurite.
2. **Given** the timer has fired, **When** the reader checks the queue using `az storage queue message list` (via Azurite), **Then** the message body matches the expected format `trigger-fired-at-<timestamp>`.
3. **Given** the host is restarted, **When** the timer fires again, **Then** a new message is placed on the queue (idempotent, no duplicate processing concern for this chapter).

---

### User Story 2 - Reader sees the queue trigger process a message (Priority: P2)

A reader starts the local Functions host and the queue trigger function reads a message from the `outgoing` queue that was placed by the timer trigger. The reader observes the log output confirming the binding worked.

**Why this priority**: The queue trigger already exists in the codebase (REQ-07 existing code at lines 169-179). This story verifies the full bind-and-process cycle is observable.

**Independent Test**: Place a message on the `outgoing` queue via Azurite, start the host, and observe the queue trigger logs the message body.

**Acceptance Scenarios**:

1. **Given** a message exists on the `outgoing` queue in Azurite, **When** the host starts and the queue trigger fires, **Then** the log shows "Python queue trigger processed a queue item" with the message body.
2. **Given** the queue is empty, **When** the host starts, **Then** the queue trigger does not fire and no message is logged.

---

### User Story 3 - Reader adds a blob storage output binding to the timer trigger (Priority: P3)

A reader extends the timer trigger to also write a blob to Azure Blob storage using the Azurite emulator locally. The reader can verify the blob was created in a designated container.

**Why this priority**: This chapter introduces blob storage bindings alongside the existing queue binding. Readers need to see both binding types work with the same Azurite setup.

**Independent Test**: After the timer fires, check that a blob exists in the Azurite blob container with expected content.

**Acceptance Scenarios**:

1. **Given** the timer trigger is configured with a blob output binding, **When** the timer fires, **Then** a blob is created in the Azurite blob container with a name based on the schedule timestamp.
2. **Given** the blob container is checked after host restart + timer fire, **Then** the blob persists for that run (ephemeral per constitution IV).

---

### User Story 4 - Reader understands the connection string and Azurite configuration (Priority: P4)

After following the chapter, the reader can explain the connection string used for Azurite (`UseDevelopmentStorage=true` or the Azurite endpoint), how it differs from a live Azure connection string, and why the emulator is preferred per constitution IV.

**Why this priority**: The audience is new to both technologies; without the mental model, the mechanics are cargo-culted. This understanding is also a prerequisite for the deployment chapter (live Azure resources).

**Independent Test**: Read the chapter top-to-bottom; confirm every mechanism above is explained in plain language with observed evidence, and the self-check can be answered from the chapter alone.

**Acceptance Scenarios**:

1. **Given** the chapter document, **When** a beginner reads it top-to-bottom, **Then** each non-obvious term (Azurite, connection string, development storage) is defined at or before first use.
2. **Given** the chapter's self-check exercise, **When** a reader answers it using only the chapter, **Then** the answer key confirms correct answers.

---

## Edge Cases

- **What happens when the timer fires while Azurite is not running?** The host logs an error about the storage connection; the chapter shows the observed error message and explains how to start Azurite (`azurite -s` or via Docker).
- **What happens when the queue name conflicts with an existing queue?** Azurite creates the queue on first write; the chapter documents this behavior so readers are not surprised.
- **What happens when the blob container name is invalid?** The host fails at startup with a visible error; the chapter shows the message and the fix.
- **What happens when the timer fires rapidly (multiple firings before host restart)?** Multiple messages accumulate on the queue; the chapter notes this is expected and demonstrates the binding behavior.
- **What happens when the reader commits the real local settings file despite the gitignore?** The chapter explains gitignore only prevents *untracked* files and shows how to un-track an already-tracked file.

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: A tutorial chapter MUST exist covering triggers and bindings (timer trigger + queue + blob storage) for beginners, demonstrating only demonstrably running behavior with the Azurite emulator.
- **FR-002**: The timer trigger already present in `function_app.py` (lines 147-179) MUST continue to function, writing a message to the `outgoing` queue storage output binding using Azurite.
- **FR-003**: A blob storage output binding MUST be added to the timer trigger, writing a blob to an Azurite-local container. The blob name must include the schedule timestamp.
- **FR-004**: The queue trigger already present in `function_app.py` (lines 169-179) MUST continue to function, reading messages from the `outgoing` queue using the `AzureWebJobsStorage` connection string.
- **FR-005**: The example settings twin (`local.settings.json.example`) MUST contain every key the code reads for storage connections, with placeholder values; the real `local.settings.json` MUST remain gitignored.
- **FR-006**: The chapter MUST explain the Azurite emulator connection string (`UseDevelopmentStorage=true` or `AccountName=devstoreaccount1;AccountKey=...`) and how it maps to the `AzureWebJobsStorage` environment variable.
- **FR-007**: All changed code MUST pass lint/format gates; all documented bindings MUST be exercised with real requests during development and recorded in a verification log.
- **FR-008**: The README MUST stay accurate (any new binding configuration reflected in run/smoke-check instructions).
- **FR-009**: The specification MUST depend on REQ-03 (configuration & settings) — the `AzureWebJobsStorage` connection string is read from `local.settings.json` as established in that requirement.

### Key Entities *(include if feature involves data)*

- **Timer trigger**: a function that fires on a schedule (`0 */5 * * *`), receives a `myTimer` binding, and has output bindings for queue and blob storage.
- **Queue output binding**: `func.Out[func.Queue("outgoing")]` — writes a message to the `outgoing` queue.
- **Queue trigger**: reads messages from the `outgoing` queue using the `AzureWebJobsStorage` connection string.
- **Blob output binding**: `func.Out[func.Blob("samples-workitems/{rand-guid}", ...)]` — writes a blob to the `samples-workitems` container in Azurite.
- **Azurite emulator**: local Azure storage emulator (`azurite -s`) that mimics Azure Storage services for local development.
- **Connection string**: `UseDevelopmentStorage=true` or the Azurite endpoint, sourced from `AzureWebJobsStorage` in `local.settings.json`.

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A reader can start Azurite, start the local Functions host, and observe the timer trigger fire a message to the `outgoing` queue within 5 minutes of the schedule.
- **SC-002**: A reader can verify the queue message appears in Azurite using `az storage queue message list` or the Azurite dashboard.
- **SC-003**: A reader can verify a blob is created in the Azurite blob container after the timer fires, with a name containing the schedule timestamp.
- **SC-004**: Zero tracked files contain real credentials (scan passes — `local.settings.json` is gitignored, only the example twin with placeholders is committed).
- **SC-005**: Every documented binding was exercised with a real request/local host run during development; results recorded in a verification log.
- **SC-006**: Lint and format checks pass on the full changed codebase.
- **SC-007**: The `local.settings.json.example` file is updated with any new connection strings/placeholders, and the real `local.settings.json` remains untracked.

---

## Assumptions

- Azurite is installed and can be started locally (`azurite -s` or via Docker) per constitution IV ("Emulator preferred per constitution IV").
- The `AzureWebJobsStorage` connection string is read from `local.settings.json` as established in REQ-03, with the value `UseDevelopmentStorage=true` for Azurite local development.
- The timer schedule `0 */5 * * *` fires every 5 minutes; readers should expect a brief wait for the first firing during demos.
- The existing timer trigger code (lines 147-179 of `function_app.py`) and queue trigger code (lines 169-179) serve as the foundation; new blob binding code is added alongside them.
- No cloud resources are created in this feature; Azurite provides local storage emulation. Cloud mapping is explained conceptually for the later deployment chapter.
- Python `os.environ` access with `.get()` default is the simplest compliant mechanism for reading settings (no new dependencies).
- The `local.settings.json.example` twin pattern (committed with placeholders) continues to be the mechanism for sharing configuration structure.