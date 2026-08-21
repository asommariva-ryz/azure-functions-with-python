# 05 — REST API endpoints

This chapter adds a minimal REST API surface on top of the existing Azure Functions
Python app. The app already had three handlers (`HttpExample`, `Greet`,
`ConfiguredGreeting`). This chapter adds two more:

- **`GET /api/tasks`** — returns the in-memory task list as JSON
- **`POST /api/tasks`** — creates a new task from a JSON body

These endpoints demonstrate path/query parameters, JSON request/response bodies,
status codes (200, 201, 400), and error handling — all without a database,
keeping the tutorial simple and reproducible.

## What you'll learn

- How to define multiple HTTP routes in the same `function_app.py` entry point
- How to read JSON bodies from incoming requests
- How to return JSON responses with explicit status codes
- How to handle validation errors (missing required fields)
- How to use query parameters to filter results
- How to test the new endpoints with `curl` and with pytest

## Prerequisites

- Python 3.11 (pinned via `.python-version`; 3.11.16 on this machine)
- Azure Functions Core Tools 4.x (`func`). Check: `func --version`
- `pip install -r requirements.txt` and `pip install -r requirements-dev.txt`
- `local.settings.json` copied from `local.settings.json.example` (gitignored)
- `curl` (or a browser) for manual smoke checks

## Running the app locally

```bash
func start
```

The host starts on `http://localhost:7071`. Keep this terminal running while
working through the chapter.

## Request matrix

The table below lists every documented route, the curl command to invoke it,
and the expected response body. Run each curl command in a separate terminal
while `func start` is active.

| Route | Method | curl command | Expected response |
|-------|--------|--------------|-------------------|
| `/api/HttpExample` | GET | `curl "http://localhost:7071/api/HttpExample?name=Verify"` | `Hello, Verify. This HTTP triggered function executed successfully.` |
| `/api/greet/Verify` | GET | `curl "http://localhost:7071/api/greet/Verify"` | `Hello, Verify! This response came from the Greet function.` |
| `/api/configured-greeting` | GET | `curl "http://localhost:7071/api/configured-greeting"` | `Hello! This response came from the ConfiguredGreeting function.` (uses default `GreetingWord`) |
| `/api/tasks` | GET | `curl "http://localhost:7071/api/tasks"` | `[{"id":"1","title":"Buy milk","completed":false,"created_at":"..."}, …]` (JSON array) |
| `/api/tasks` | POST | `curl -X POST "http://localhost:7071/api/tasks" -H "Content-Type: application/json" -d '{"title":"Buy milk"}'` | `{"id":"2","title":"Buy milk","completed":false,"created_at":"..."}` (JSON object, status 201) |
| `/api/tasks?filter=completed` | GET | `curl "http://localhost:7071/api/tasks?filter=completed"` | Only tasks where `"completed": true` (JSON array, possibly empty) |
| `/api/tasks` | POST (missing title) | `curl -X POST "http://localhost:7071/api/tasks" -H "Content-Type: application/json" -d '{}'` | `{"error":"Missing required field: title"}` (JSON, status 400) |
| `/api/tasks` | POST (invalid JSON) | `curl -X POST "http://localhost:7071/api/tasks" -H "Content-Type: application/json" -d 'not json'` | `{"error":"Invalid JSON body"}` (JSON, status 400) |

## Status codes explained

| Code | Meaning | When you see it |
|------|---------|-----------------|
| **200** | OK | The request succeeded and a body is returned (GET routes) |
| **201** | Created | A new resource was created successfully (POST route with valid body) |
| **400** | Bad Request | The request was malformed — typically missing or invalid JSON body |
| **default** | 200 | If no explicit status code is returned, the function defaults to 200 |

## Self-check exercise

**Predict the outcome** of each curl command below **before** running it. Then
run the command and verify the actual response matches your prediction.

1. `curl "http://localhost:7071/api/tasks?filter=completed"` — what do you expect?
2. `curl -X POST "http://localhost:7071/api/tasks" -H "Content-Type: application/json" -d '{}'` — what status and body?
3. `curl "http://localhost:7071/api/tasks"` — what does the GET return when tasks exist?

**Answer key** (verify against the live app):

1. Returns only tasks where `"completed": true`. If no tasks are marked completed, returns `[]`.
2. Status **400**, body `{"error":"Missing required field: title"}`.
3. Returns the full JSON array of all tasks currently in memory (grows with each POST).

## Next steps

After completing this chapter, proceed to the next tutorial chapter, which adds
third-party dependencies and shows how to package them in `requirements.txt`.