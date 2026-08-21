# Contract: Local HTTP Endpoint — `HttpExample`

**Feature**: 001-scaffold-project | **Date**: 2026-08-21

The only external interface this feature exposes is the template function's
local HTTP endpoint, served by `func start`. This contract is what
quickstart.md validates and what later chapters must not silently break.

## Endpoint

```
GET http://localhost:7071/api/HttpExample
```

- **Host/port**: `localhost:7071` (Core Tools default; override with
  `func start --port <port>` changes the port but not the path).
- **Route prefix**: `/api/` (Functions host default).
- **Auth**: `anonymous` locally (auth levels are not enforced by Core Tools).
- **Methods**: GET is the documented method. The generated decorator does not
  restrict methods, so the host will accept others; only GET semantics are
  contractual at this stage.

## Request

| Parameter | In | Required | Description |
|-----------|----|----------|-------------|
| `name` | query string | no | Personalizes the greeting. A JSON body `{"name": "…"}` is also honored by the template code, but query-string usage is the documented form for beginners. |

Example: `GET /api/HttpExample?name=Tutorial`

## Responses

### 200 OK — with name

```text
Hello, {name}. This HTTP triggered function executed successfully.
```

Content-Type: `text/plain`. Verified empirically:
`?name=Tutorial` → `Hello, Tutorial. This HTTP triggered function executed successfully.`

### 200 OK — without name

```text
This HTTP triggered function executed successfully. Pass a name in the query string or in the request body for a personalized response.
```

Content-Type: `text/plain`.

## Error behavior

Not contractual at this stage (template defines no error paths beyond Azure
Functions' own 500 handling for unhandled exceptions).

## Stability expectations

Later chapters may add functions and routes, but this endpoint's method, path,
and the two 200 responses above must remain unchanged unless a chapter
explicitly documents a migration.
