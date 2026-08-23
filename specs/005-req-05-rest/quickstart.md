# Quickstart: REQ-05-rest-api Validation

*Runnable validation scenarios that prove the feature works end-to-end. Prerequisites must be met first.*

## Prerequisites

1. **Python 3.11** installed and the project venv activated:
   ```bash
   python3.11 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. **Azure Functions Core Tools** 4.13.0 installed:
   ```bash
   func --version  # should print 4.13.0 or similar
   ```
3. **Azurite** (emulator, if storage chapters apply; N/A for this in-memory demo):
   - Or start Azurite Docker container: `docker run -p 10000:10000 -p 10001:10001 mcr.microsoft.com/azure-storage/azurite`
4. **Project setup completed** (one-time):
   ```bash
   cp local.settings.json.example local.settings.json
   # Edit local.settings.json if needed; the file is gitignored
   ```

## Run the local function host

```bash
func start
```

> The host will start and listen on `http://localhost:7071` (default). All documented routes will be available at this base URL.

## Verification: copy-paste curl checks

Run each curl command below. Each should return the documented status code and response body.

### 1. GET /tasks — list all tasks

```bash
curl http://localhost:7071/tasks
```

**Expected**: `200` with JSON array (possibly `[]` if no tasks have been created yet).

### 2. POST /tasks — create a new task

```bash
curl -X POST -H "Content-Type: application/json" -d '{"title":"Buy groceries"}' http://localhost:7071/tasks
```

**Expected**: `201` with JSON task object like:
```json
{ "id": "1", "title": "Buy groceries", "completed": false, "created_at": "2026-...Z" }
```

### 3. GET /tasks/{id} — retrieve a task by ID

```bash
curl http://localhost:7071/tasks/1
```

**Expected**: `200` with the task JSON object if the ID exists; or `404` if the ID does not exist.

### 4. GET /tasks?filter=completed — filter completed tasks

```bash
curl "http://localhost:7071/tasks?filter=completed"
```

**Expected**: `200` with JSON array of tasks where `completed=true`. If no completed tasks, `[]`.

### 5. Existing route: HttpExample (regression check)

```bash
curl http://localhost:7071/api/HttpExample
```

**Expected**: `200` with `"Hello, ... This HTTP triggered function executed successfully."`

### 6. Existing route: greet/{name} (regression check)

```bash
curl http://localhost:7071/api/greet/Alice
```

**Expected**: `200` with `"Hello, Alice! This response came from the Greet function."`

### 7. Existing route: configured-greeting (regression check)

```bash
curl http://localhost:7071/api/configured-greeting
```

**Expected**: `200` with `"{GreetingWord}! This response came from the ConfiguredGreeting function."` (defaults to `"Hello!"` if `GreetingWord` env var not set).

---

## Verification: lint/format gate

```bash
ruff check . && ruff format --check .
```

**Expected**: Zero errors (ruff.toml excludes `docs/`).

---

## Verification: automated tests

```bash
pytest
```

**Expected**: Green test suite (covers all REST API handlers and behaviors).

---

## Cleanup

Stop the host with `Ctrl+C`. No persistent resources are created (in-memory only per constitution IV). If you started Azurite, stop its Docker container.

---

**Note**: If any check fails, consult the `research.md` and `data-model.md` artifacts for the intended behavior, and the `contracts/http-endpoints.md` for pinned status codes and response formats.