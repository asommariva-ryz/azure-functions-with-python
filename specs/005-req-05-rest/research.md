# Research: REQ-05-rest-api Azure Functions Python patterns

## 1. `func.HttpRequest` constructor for new REST endpoints

In Azure Functions Python v2, `func.HttpRequest` is constructed automatically by the framework when a request arrives. The handler signature receives `req: func.HttpRequest`, and the framework populates the following accessible attributes:

- **`req.method`**: HTTP method (e.g., "GET", "POST", "PUT", "DELETE")
- **`req.url`**: The full URL as a string
- **`req.params`**: Query string parameters — accessed via `req.params.get("name")`
- **`req.route_params`**: Path route parameters — accessed via `req.route_params.get("name")` (only available when the route contains `{parameter}` placeholders)
- **`req.get_body()`**: Raw request body as bytes
- **`req.get_json()`**: Parsed JSON body as `dict` (throws `ValueError` if body is not valid JSON)
- **`req.headers``: HTTP headers as a `CaseInsensitiveDict`

**Typical pattern for new endpoints**:

```python
import azure.functions as func


@app.route(route="tasks", auth_level=func.AuthLevel.ANONYMOUS)
def tasks(req: func.HttpRequest) -> func.HttpResponse:
    # Query/route params
    name = req.params.get("name")
    task_id = req.route_params.get("id")  # only if route is "{id}"

    # JSON body (POST only)
    try:
        body = req.get_json()
        title = body.get("title")
        completed = body.get("completed", False)
    except ValueError:
        # Body was not valid JSON or absent
        return func.HttpResponse(
            "Invalid JSON body",
            status_code=400,
        )
```

**Note**: The `func.HttpRequest` object is NOT manually constructed in normal operation — the Functions runtime creates it and passes it to the handler. The constructor `func.HttpRequest(method, url, body, headers, params)` exists for testing scenarios (e.g., `func.HttpRequest("GET", url, None, {}, {"name": "Alice"})`).

---

## 2. How POST JSON body flows from `func.HttpRequest` to handler function

When a client sends an HTTP POST request with `Content-Type: application/json` and a JSON body:

1. The Azure Functions runtime receives the raw HTTP request
2. The runtime parses the body and content type
3. `func.HttpRequest.get_json()` is called internally or manually to extract the payload
4. The handler function receives the parsed dict via `req.get_json()`

**Flow diagram**:

```
Client POST { "title": "Buy milk", "completed": false }
        ↓
Azure Functions runtime
        ↓
sets req.body (bytes) and content-type header
        ↓
Handler: body = req.get_json()  →  {"title": "Buy milk", "completed": false}
        ↓
Handler processes the dict
```

**Key points**:
- `req.get_json()` will raise `ValueError` if the body is empty or not valid JSON — always wrap in try/except
- The `Content-Type` header must be `application/json` for `get_json()` to work automatically
- If the body is not JSON, `req.get_body()` returns the raw bytes, which the handler can parse manually
- Default values for missing fields should be provided via `.get()` with fallbacks

---

## 3. How path params with `route_params` work

When a route is defined with `{parameter}` placeholders, the Azure Functions runtime extracts the values from the URL path and makes them available via `req.route_params`.

**Route definition**:
```python
@app.route(route="tasks/{id}", auth_level=func.AuthLevel.ANONYMOUS)
def get_task(req: func.HttpRequest) -> func.HttpResponse:
    task_id = req.route_params.get("id")
    ...
```

**URL mapping**:
- `GET /tasks/123` → `req.route_params.get("id")` returns `"123"`
- `GET /tasks/abc-456` → `req.route_params.get("id")` returns `"abc-456"`

**Multiple route params**:
```python
@app.route(route="tasks/{taskId}/comments/{commentId}", ...)
def get_comment(req: func.HttpRequest) -> func.HttpResponse:
    task_id = req.route_params.get("taskId")
    comment_id = req.route_params.get("commentId")
```

**Important**: `req.route_params` is only populated when the route pattern contains `{parameter}` placeholders. For routes without parameters (e.g., `GET /tasks`), `req.route_params` will be an empty dict `{}`.

**Query parameters** are separate from route params and are accessed via `req.params.get("filter")`.

---

## 4. Status codes to pin in contracts/http-endpoints.md

Per the feature spec (FR-001 through FR-009), the following status codes are documented:

| Status Code | Meaning | When Returned |
|---|---|---|
| **200** | OK | Successful GET operations — `GET /tasks` (list), `GET /tasks/{id}` (by ID) |
| **201** | Created | Successful POST/create — `POST /tasks` (create new task) |
| **400** | Bad Request | Missing or malformed input — e.g., POST JSON without `title`, invalid query params |
| **404** | Not Found | Task not found — e.g., `GET /tasks/{id}` with invalid/non-existent ID |
| **500** | Internal Server Error | Unexpected server errors — unhandled exceptions in handler |

**Rationale**: These five codes cover the full range of scenarios a beginner REST API would encounter, align with REST conventions (as specified in the clarification answers), and match the status codes already defined in the spec's Functional Requirements (FR-005 through FR-009).