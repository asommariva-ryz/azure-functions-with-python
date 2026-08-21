# Contract: Local HTTP Endpoints — `HttpExample` + `Greet` + `ConfiguredGreeting`

**Feature**: 003-configuration-settings | **Date**: 2026-08-21

The external interfaces this feature exposes are the three local HTTP endpoints
served by `func start`. Endpoints 1–2 are inherited unchanged from
[002-entry-point/contracts/http-endpoints.md](../002-entry-point/contracts/http-endpoints.md)
and MUST stay byte-identical (FR-003); they are restated here because the
chapter documents all routes side by side. Endpoint 3 is new and its responses
depend on configuration state, so each pinned body names the state that
produces it.

## Common

- **Host/port**: `localhost:7071` (Core Tools default; `func start --port`
  changes the port, not the paths).
- **Route prefix**: `/api/` (Functions host default).
- **Auth**: `anonymous` locally (auth levels are not enforced by Core Tools).
- **Startup listing**: the host's `Functions:` block lists every declared
  function alphabetically with its full URL. With this feature's entry point
  it reads:

  ```text
  Functions:

  	ConfiguredGreeting:  http://localhost:7071/api/configured-greeting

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

## Endpoint 2 — `GET /api/greet/{name}` (unchanged)

| Parameter | In | Required | Description |
|-----------|----|----------|-------------|
| `{name}` | route path | **yes** | Route placeholder; read via `req.route_params.get("name")`; URL-decoded by the host (`%20` → space) |

### 200 OK — placeholder filled

```text
Hello, {name}! This response came from the Greet function.
```

Verified: `/api/greet/Alice` → `Hello, Alice! This response came from the Greet function.`

### 404 Not Found — placeholder missing

`GET /api/greet` (no `{name}` segment) matches no declared route → **404**
with an empty body.

## Endpoint 3 — `GET /api/configured-greeting` (new)

No parameters. The response reflects the environment variable `GreetingWord`
at request time; the host populates it from `"Values"` in
`local.settings.json` at startup.

| Configuration state | Response body (200 OK) |
|---------------------|------------------------|
| Key absent from `Values` | `Hello! This response came from the ConfiguredGreeting function.` |
| Key present with a value, e.g. `"Ahoy"` | `Ahoy! This response came from the ConfiguredGreeting function.` |
| Fresh copy of `local.settings.json.example` (`"CHANGE_ME"`) | `CHANGE_ME! This response came from the ConfiguredGreeting function.` |
| Key present but empty string (`""`) | `Hello! This response came from the ConfiguredGreeting function.` — empty values are not injected as environment variables, so the default applies (observed, research.md D5) |

All four states verified against Core Tools 4.13.0 during planning probes.
A change to the setting becomes visible only after the host is restarted
(research.md D4).

## Error behavior

Inherited from the REQ-02 contract, all still true:

- **Undocumented path** (e.g. `GET /api/nosuchroute`) → **404**, empty body.
  The startup listing is the authoritative map of existing routes.
- **Overlapping routes**: host reports a conflict at startup and serves only
  the surviving function; overlapping routes MUST be avoided.
- **Malformed declaration**: worker fails to index the app at startup;
  host stays up but every path returns 404 until the file is fixed.

New in this feature — settings-file failures happen *before* any endpoint
exists (the host exits; nothing answers on port 7071):

- **Invalid JSON in `local.settings.json`** → startup fails immediately with:
  `Failed to read app settings file at '<abs-path>/local.settings.json'. Ensure it is a valid JSON file. …`
  followed by `Can't determine project language from files. …` and
  `Worker runtime cannot be 'None'. Please set a valid runtime.` Fix the JSON,
  start again.
- **`Values` object missing entirely** → startup fails with the last two lines
  above (language undetectable, runtime unknown), because
  `FUNCTIONS_WORKER_RUNTIME` lives inside `Values`.

## Stability expectations

Later chapters may add functions and routes, but all three endpoints above keep
their methods, paths, and response bodies unchanged unless a chapter explicitly
documents a migration. The startup-listing shape (one line per function,
alphabetical) remains stable teaching material. The settings mechanism itself
(file → env var → `os.environ.get`) is the pattern later chapters reuse for
storage connection strings and cloud app settings.
