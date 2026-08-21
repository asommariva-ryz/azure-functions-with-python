# Contract: Local HTTP Endpoints — `HttpExample` + `Greet`

**Feature**: 002-entry-point | **Date**: 2026-08-21

The external interfaces this feature exposes are the two local HTTP endpoints
served by `func start`. This contract is what quickstart.md validates, what
the chapter must document exactly (FR-003), and what later chapters must not
silently break. Endpoint 1 is inherited unchanged from
[001-scaffold-project/contracts/http-endpoint.md](../001-scaffold-project/contracts/http-endpoint.md);
it is restated here because the chapter documents both routes side by side.

## Common

- **Host/port**: `localhost:7071` (Core Tools default; `func start --port`
  changes the port, not the paths).
- **Route prefix**: `/api/` (Functions host default).
- **Auth**: `anonymous` locally (auth levels are not enforced by Core Tools).
- **Startup listing**: the host's `Functions:` block lists every declared
  function with its full URL. With this feature's entry point it reads:

  ```text
  Functions:

  	Greet:  http://localhost:7071/api/greet/{name}

  	HttpExample:  http://localhost:7071/api/HttpExample
  ```

## Endpoint 1 — `GET /api/HttpExample` (unchanged)

| Parameter | In | Required | Description |
|-----------|----|----------|-------------|
| `name` | query string | no | Personalizes the greeting (JSON body fallback unchanged) |

### 200 OK — with name

```text
Hello, {name}. This HTTP triggered function executed successfully.
```

Verified: `?name=Tutorial` → `Hello, Tutorial. This HTTP triggered function executed successfully.`

### 200 OK — without name

```text
This HTTP triggered function executed successfully. Pass a name in the query string or in the request body for a personalized response.
```

## Endpoint 2 — `GET /api/greet/{name}` (new)

| Parameter | In | Required | Description |
|-----------|----|----------|-------------|
| `{name}` | route path | **yes** | Route placeholder; read via `req.route_params.get("name")`; URL-decoded by the host (`%20` → space) |

Example: `GET /api/greet/Alice`

### 200 OK — placeholder filled

```text
Hello, {name}! This response came from the Greet function.
```

Content-Type: `text/plain`. Verified: `/api/greet/Alice` →
`Hello, Alice! This response came from the Greet function.`

### 404 Not Found — placeholder missing

`GET /api/greet` (no `{name}` segment) matches no declared route → **404**
with an empty body.

## Error behavior

- **Undocumented path** (e.g. `GET /api/nosuchroute`) → **404**, empty body.
  The startup listing is the authoritative map of existing routes.
- **Overlapping routes** (two functions declaring the same route): the host
  reports a conflict at startup —
  `The '<Name>' function is in error: The route specified conflicts with the route defined by function '<Other>'.` —
  and serves only the surviving function. Overlapping routes MUST be avoided;
  they make URL→handler mapping ambiguous.
- **Malformed declaration** (e.g. a typo'd decorator): the worker fails to
  index the app at startup — the `func start` terminal shows
  `Worker failed to index functions` plus a Python traceback naming the
  offending line, followed by `No job functions found.`; the host stays up but
  every path returns 404 until the file is fixed.

## Stability expectations

Later chapters may add functions and routes, but both endpoints above keep
their methods, paths, and response bodies unchanged unless a chapter
explicitly documents a migration. The startup-listing shape (one line per
function) is also stable teaching material.
