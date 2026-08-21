# Data Model: REQ-05-rest-api Task entity

## Entity: Task

A single task in the in-memory task list.

| Field | Type | Description | Validation |
|---|---|---|---|
| `id` | `str` | Unique identifier for the task. Auto-generated as a short UUID or incrementing integer string. | Required; must be unique per task |
| `title` | `str` | Short description of the task. | Required; max 100 characters |
| `completed` | `bool` | Completion status. Defaults to `False`. | Optional; defaults to `False` |
| `created_at` | `str` (ISO 8601) | Timestamp of when the task was created. | Set on creation; read-only |

## In-memory storage

- Tasks exist only in an in-memory list during the running of the function app.
- Tasks are lost when the function app stops (ephemeral demo resource per constitution IV).
- No persistent storage, no database, no cloud storage (simplicity per constitution V).

## Validation rules (from FR-001 through FR-009)

| Requirement | Validation |
|---|---|
| **FR-001**: `GET /tasks` returns list of tasks (status 200) | Returns JSON array of Task objects; empty array `[]` if no tasks exist |
| **FR-002**: `POST /tasks` creates a new task from JSON body (status 201) | Validates that `title` is present and non-empty; returns 400 if missing/malformed |
| **FR-003**: Path parameter `{id}` for retrieving/updating a task by ID | `id` extracted from route path; task looked up by ID in memory; 404 if not found |
| **FR-004**: Query parameter `?filter=completed` for filtering tasks | Filters the task list by `completed` boolean value; returns matching tasks only |
| **FR-005**: Return status 200 for successful GET operations | All successful GET responses use status 200 |
| **FR-006**: Return status 201 for successful POST/create operations | All successful POST responses use status 201 |
| **FR-007**: Return status 400 for bad request (missing or malformed input) | Missing `title` in POST body; invalid JSON returns 400 |
| **FR-008**: Return status 404 for task not found (invalid ID) | `GET /tasks/{id}` with non-existent ID returns 404 |
| **FR-009**: Return status 500 for unexpected server errors | Unhandled exceptions in handler return 500 |

## Example Task objects

```json
{ "id": "1", "title": "Buy groceries", "completed": false, "created_at": "2026-08-21T10:00:00Z" }
{ "id": "2", "title": "Finish report", "completed": true, "created_at": "2026-08-21T10:05:00Z" }
```