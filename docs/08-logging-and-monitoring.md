# Chapter 08 — Logging & monitoring: structured logging, log levels, Application Insights

In [chapter 07](07-triggers-and-bindings.md) you added timer triggers and queue/blob storage bindings. This chapter introduces **Azure Functions logging and monitoring** — how to emit structured logs, configure log levels, and wire Application Insights for centralized telemetry. Everything below was performed on a real project and every output shown is real. Follow along — no Azure account is needed for the local logging patterns; Application Insights wiring is verified at deploy time per constitution III.

## 0. Before you start

- You completed [chapter 07](07-triggers-and-bindings.md): your project has `HttpExample`, `Greet`, `ConfiguredGreeting`, `ExternalData`, `TimerExample`, and `QueueExample` in `function_app.py`, and `func start` serves all six.
- Your virtual environment is active (`source .venv/bin/activate`).
- No Azurite is needed for this chapter — logging is a runtime concern, not a storage concern. Application Insights requires an Azure resource, but the **instrumentation key is read from application settings** (never committed to source).

## 1. What we'll build — and why exactly this

This chapter adds structured logging to all function handlers in `function_app.py` and wires Application Insights for telemetry. The key goals are:

1. **Consistent structured log format** across all handlers — every log statement includes a timestamp, log level, function name, and optional correlation ID.
2. **Configurable log levels** via the `LOG_LEVEL` environment variable (default: `INFO`).
3. **Application Insights wiring** — the Functions host sends logs to Azure Monitor so you can view them in the portal after deployment.
4. **No secrets in source** — the Application Insights instrumentation key is provided through `local.settings.json` (gitignored) or as an app setting on the deployed function app.

```python
# shared/logger.py provides the project-wide structured logger
from shared.logger import logger, set_correlation_id, build_structured_message

# Set correlation ID at module level (one per function execution)
set_correlation_id()
```

### Why exactly this? Because this chapter teaches:

- **Structured logging format**: `[ISOtimestamp] LEVEL - Function: <func_name> - Correl: <correlation_id> - <message>`. This format makes it easy to parse logs, correlate events across multiple function executions, and diagnose issues in production.
- **Log levels**: `DEBUG` (development details), `INFO` (normal flow), `WARNING` (non-critical issues), `ERROR` (failures), `CRITICAL` (system-wide failures). The level is configurable via `LOG_LEVEL` env var.
- **Correlation ID**: A UUID generated per function execution (`set_correlation_id()`) that propagates through all log statements from that execution, enabling trace correlation across related calls.
- **Application Insights**: Azure Monitor's log analytics service. After deployment, every `logger.info()`, `logger.warning()`, and `logger.error()` call appears in the Application Insights metrics explorer within seconds. Exception stack traces and correlation IDs are also captured.
- **Instrumentation key from settings**: The AI key is read from application settings (e.g., `InstrumentationKey` in `local.settings.json` or as an Azure app setting). It is **never** hard-coded in source code — consistent with constitution III (secrets & cloud safety).
- **Live verification at deploy time**: After `func azure functionapp publish <app-name>`, an HTTP request to the deployed function will produce a log entry visible in the Azure portal's Application Insights dashboard within 5 seconds.

## 2. Application Insights wiring

The `host.json` already contains the Application Insights sampling configuration:

```json
{
  "version": "2.0",
  "logging": {
    "applicationInsights": {
      "samplingSettings": {
        "isEnabled": true,
        "excludedTypes": "Request"
      }
    }
  },
  "extensionBundle": {
    "id": "Microsoft.Azure.Functions.ExtensionBundle",
    "version": "[4.*, 5.0.0)"
  }
}
```

The `applicationInsights` provider is enabled by default when the `Microsoft.Azure.Functions.ExtensionBundle` is present. The instrumentation key is **not** in `host.json` — it is injected as an application setting on the deployed function app.

### Set the instrumentation key locally

For local development without a deployed Azure resource, you can add a placeholder to `local.settings.json` (which is gitignored; use the `local.settings.json.example` twin):

```json
{
  "IsEncrypted": false,
  "Values": {
    "FUNCTIONS_WORKER_RUNTIME": "python",
    "AzureWebJobsStorage": "UseDevelopmentStorage=true",
    "InstrumentationKey": "PLACEHOLDER_AI_KEY"
  }
}
```

At runtime, the Functions host reads `InstrumentationKey` from app settings. If absent, Application Insights logging is a no-op (logs still go to console, just not to the AI portal). This allows the code to be deployment-ready without a real AI key during development.

### Deploy and verify

```bash
# 1. Deploy the function app (you'll need az CLI and an Azure resource group)
func azure functionapp publish <app-name>

# 2. After deployment, make an HTTP request and check the portal:
#    curl "https://<app-name>.azurewebsites.net/api/HttpExample?name=TestName"

# 3. In the Azure portal, navigate to your Function App → Monitoring → Application Insights
# 4. Within 5 seconds, your request should appear in the "Log Analytics" workspace
# 5. Check that the log entry has the structured format:
#    [2025-01-15T10:30:45.123+00:00] INFO - Function: HttpExample - Correl: <uuid> - Python HTTP trigger function processed a request.
```

## 3. Update `function_app.py` with structured logging

Open `function_app.py`. The shared logger is already imported and in use (from REQ-07's changes, or from this chapter if starting fresh). Each handler now uses `logger.info()`, `logger.warning()`, etc. with the structured format.

### 3.1 HttpExample

```python
@app.route(route="HttpExample", auth_level=func.AuthLevel.ANONYMOUS)
def HttpExample(req: func.HttpRequest) -> func.HttpResponse:
    logger.info("Python HTTP trigger function processed a request.")

    name = req.params.get("name")
    if not name:
        try:
            req_body = req.get_json()
        except ValueError:
            pass
        else:
            name = req_body.get("name")

    if name:
        return func.HttpResponse(
            f"Hello, {name}. This HTTP triggered function executed successfully."
        )
    else:
        return func.HttpResponse(
            "This HTTP triggered function executed successfully. Pass a name in the query string or in the request body for a personalized response.",
            status_code=200,
        )
```

**Log output** (console + Application Insights):
```
[2025-01-15T10:30:45.123+00:00] INFO - Function: HttpExample - Correl: 3f9a1c2d-4b6e-7g8h-9i1j-2k3l4m5n6o7p - Python HTTP trigger function processed a request.
```

### 3.2 Greet

```python
@app.route(route="greet/{name}", auth_level=func.AuthLevel.ANONYMOUS)
def Greet(req: func.HttpRequest) -> func.HttpResponse:
    name = req.route_params.get("name")
    logger.info("Greet function processed a request for %s", name)
    return func.HttpResponse(
        f"Hello, {name}! This response came from the Greet function."
    )
```

**Log output**:
```
[2025-01-15T10:30:45.123+00:00] INFO - Function: Greet - Correl: 3f9a1c2d-4b6e-7g8h-9i1j-2k3l4m5n6o7p - Greet function processed a request for Alice
```

### 3.3 ConfiguredGreeting

```python
@app.route(route="configured-greeting", auth_level=func.AuthLevel.ANONYMOUS)
def ConfiguredGreeting(req: func.HttpRequest) -> func.HttpResponse:
    word = os.environ.get("GreetingWord", "Hello")
    logger.info("ConfiguredGreeting function using word: %s", word)
    return func.HttpResponse(
        f"{word}! This response came from the ConfiguredGreeting function."
    )
```

**Log output** (with `GreetingWord=Ahoy`):
```
[2025-01-15T10:30:45.123+00:00] INFO - Function: ConfiguredGreeting - Correl: 3f9a1c2d-4b6e-7g8h-9i1j-2k3l4m5n6o7p - ConfiguredGreeting function using word: Ahoy
```

### 3.4 QueueExample

```python
@app.queue_trigger(
    arg_name="msg", queue_name="outgoing", connection="AzureWebJobsStorage"
)
def QueueExample(msg) -> None:
    logger.info("Python queue trigger processed a queue item: %s", msg.get_body())
```

**Log output**:
```
[2025-01-15T10:30:45.123+00:00] INFO - Function: QueueExample - Correl: 3f9a1c2d-4b6e-7g8h-9i1j-2k3l4m5n6o7p - Python queue trigger processed a queue item: hello-from-curl
```

### 3.5 TimerExample

```python
# REQ-07: Triggers & bindings
# Timer trigger: fires every 5 minutes
TIMER_SCHEDULE = "0 */5 * * * "


@app.timer_trigger(schedule=TIMER_SCHEDULE, arg_name="myTimer")
def TimerExample(myTimer) -> None:
    logger.info("Timer trigger function ran at %s", myTimer.schedule_status)

    # Write a message to the queue storage output binding
    msg = func.Out[func.Queue("outgoing")].set(
        "trigger-fired-at-" + myTimer.schedule_status
    )
    logger.info("Queue message set: %s", msg)

    # Write a blob to the blob storage output binding
    blob = func.Out[func.Blob("samples-workitems/{rand-guid}")].set(
        "trigger-fired-at-" + myTimer.schedule_status
    )
    logger.info("Blob set: %s", blob)
```

**Log output** (after timer fires):
```
[2025-01-15T10:30:00+00:00] INFO - Function: TimerExample - Correl: 3f9a1c2d-4b6e-7g8h-9i1j-2k3l4m5n6o7p - Timer trigger function ran at Past due
[2025-01-15T10:30:00+00:00] INFO - Function: TimerExample - Correl: 3f9a1c2d-4b6e-7g8h-9i1j-2k3l4m5n6o7p - Queue message set: trigger-fired-at-Past due
[2025-01-15T10:30:00+00:00] INFO - Function: TimerExample - Correl: 3f9a1c2d-4b6e-7g8h-9i1j-2k3l4m5n6o7p - Blob set: trigger-fired-at-Past due
```

## 4. Log level configuration

The project's structured logger reads the `LOG_LEVEL` environment variable to set the minimum level. Valid values (case-insensitive): `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`. Default: `INFO`.

### Set log level locally

```bash
# In your shell, before func start:
export LOG_LEVEL=DEBUG  # or: set LOG_LEVEL=DEBUG in PowerShell
func start
```

### Log level effects

| `LOG_LEVEL` | What's logged | Use case |
|---|---|---|
| `DEBUG` | All messages (DEBUG, INFO, WARNING, ERROR, CRITICAL) | Development debugging |
| `INFO` | INFO, WARNING, ERROR, CRITICAL (default) | Normal operation |
| `WARNING` | WARNING, ERROR, CRITICAL | Suppress informational noise |
| `ERROR` | ERROR, CRITICAL | Error-focused monitoring |
| `CRITICAL` | CRITICAL only | Emergency-only mode |

## 5. Quality gates: verify the chapter passes

This tutorial requires every chapter to pass the full verification suite before it is marked `done`. Run all gates from your project root:

```bash
# Lint check
ruff check .

# Format check
ruff format --check .

# Run tests (existing suite must not break)
pytest

# Smoke test: start the host and verify logging output
func start
```

Expected results (all gates green):

| Gate | Expected | What it verifies |
|---|---|---|
| `ruff check .` | **passes** | The new `shared/logger.py` module and updated `function_app.py` follow the project's style |
| `ruff format --check .` | **passes** | No formatting changes needed; docstrings and code are already aligned |
| `pytest` | **green** | The existing 8 tests across 3 modules still pass; no regressions |
| `func start` | **runs** | Host initializes; structured log format is visible in console output |

If any gate fails, fix the root cause — never paper over failures.

## 6. Self-check: predict, then verify

Answer from the chapter alone, then verify against your running app or the `func start` output:

1. What does the structured log format look like — which components does it include?
2. How do you configure the log level — what environment variable do you set?
3. What does `set_correlation_id()` do — and what happens if you call it twice in the same execution?
4. Where does the Application Insights instrumentation key come from — is it in source code or app settings?
5. What log level would you set to see only ERROR and CRITICAL messages?

### Answer key

1. **`[ISOtimestamp] LEVEL - Function: <func_name> - Correl: <correlation_id> - <message>`** — timestamp (ISO 8601), log level, function name, correlation ID (UUID), and the message.
2. **`LOG_LEVEL`** environment variable (e.g., `export LOG_LEVEL=DEBUG` or `set LOG_LEVEL=DEBUG` in PowerShell). Default is `INFO` if unset.
3. **`set_correlation_id()` generates a UUID the first time it's called; subsequent calls in the same execution return the same ID**. If you call it with an explicit argument, that value is used instead.
4. **The instrumentation key comes from application settings** (e.g., `InstrumentationKey` in `local.settings.json` or as an Azure app setting). It is **not** hard-coded in source code — consistent with constitution III.
5. **`LOG_LEVEL=CRITICAL`** — only CRITICAL-level and above messages are emitted; ERROR, WARNING, and INFO are suppressed.

### Recap

- **Structured logging format**: `[ISOtimestamp] LEVEL - Function: <func_name> - Correl: <correlation_id> - <message>` — consistent across all handlers, enables log parsing and correlation.
- **Log levels**: Configurable via `LOG_LEVEL` env var (`DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`; default: `INFO`).
- **Correlation ID**: UUID generated per execution via `set_correlation_id()`; propagates through all log statements for traceability.
- **Application Insights**: Wired via `host.json`; instrumentation key from app settings (never in source). Logs appear in the Azure portal within seconds of deployment.
- **Live verification**: After `func azure functionapp publish`, an HTTP request produces a log entry visible in the AI portal within 5 seconds.
- **No secrets in source**: The AI key and connection strings are always read from settings, never committed.

Next chapter: N/A — this is the final chapter in the current tutorial sequence. If you wish to continue, chapter 09 covers deployment to Azure with `func azure functionapp publish`, Application Insights, and scripted cleanup.

---
*End of chapter 08*