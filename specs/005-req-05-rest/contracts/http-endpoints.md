# HTTP Endpoint Contracts: REQ-05-rest-api

*Pinned contracts for all documented routes. Verified against `func start` and copy-paste curl checks.*

## Legend

- **Method**: HTTP method
- **Route**: URL path pattern (Azure Functions route decorator)
- **Status**: Expected HTTP status code on success
- **Response**: Expected JSON response body (or text)
- **Auth**: Authentication level (all ANONYMOUS for this feature)

---

### GET /tasks

| Field | Value |
|---|---|
| **Method** | `GET` |
| **Route** | `tasks` |
| **Status** | `200` |
| **Response** | `["{task objects}"]` — JSON array of Task objects (see data-model.md). Empty array `[]` if no tasks exist. |
| **Auth** | `ANONYMOUS` |
| **Query params** | `?filter=completed` — optional; filters tasks by completion status; when present, only tasks with `completed=true` are returned |

**Description**: Returns a list of all tasks in the in-memory task list. The optional `?filter=completed` query parameter restricts the list to completed tasks only.

**Curl example**:
```bash
curl http://localhost:7071/api/tasks
```

**Curl example with filter**:
```bash
curl "http://localhost:7071/api/tasks?filter=completed"
```

---

### POST /tasks

| Field | Value |
|---|---|
| **Method** | `POST` |
| **Route** | `tasks` |
| **Status** | `201` |
| **Response** | `"{task object}"` — JSON Task object representing the created task. Includes auto-generated `id` and `created_at`. |
| **Auth** | `ANONYMOUS` |
| **JSON body** | `{ "title": "string", "completed": bool (optional, default false) }` |

**Description**: Creates a new task from a JSON request body. The `title` field is required; `completed` defaults to `false` if omitted.

**Validation**: Returns 400 if `title` is missing or empty, or if the request body is not valid JSON.

**Curl example**:
```bash
curl -X POST -H "Content-Type: application/json" -d '{"title":"Buy groceries"}' http://localhost:7071/api/tasks
```

---

### GET /tasks/{id}

| Field | Value |
|---|---|
| **Method** | `GET` |
| **Route** | `tasks/{id}` |
| **Status** | `200` (found) / `404` (not found) |
| **Response** | `"{task object}"` — JSON Task object if found; or 404 with body `{"error": "Task not found"}` if the given ID does not exist. |
| **Auth** | `ANONYMOUS` |
| **Path param** | `id` — extracted from the URL path segment `{id}` via `req.route_params.get("id")` |

**Description**: Retrieves a single task by its unique ID. The `{id}` path parameter is extracted from the URL path.

**Curl example**:
```bash
curl http://localhost:7071/api/tasks/1
```

**Curl example (404)**:
```bash
curl http://localhost:7071/api/tasks/nonexistent
# Expected: 404 with error body
```

---

## Existing endpoint contracts (stable — byte-identical)

The following routes must remain byte-identical per constitution V and spec FR-009. Any change to these indicates a contract breakage:

| Method | Route | Handler | Status | Notes |
|---|---|---|---|---|
| `GET` | `HttpExample` | `HttpExample` | `200` | Existing; must not change |
| `GET` | `greet/{name}` | `Greet` | `200` | Existing; must not change |
| `GET` | `configured-greeting` | `ConfiguredGreeting` | `200` | Existing; must not change |