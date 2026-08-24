# Azure Functions with Python — a beginner tutorial

This repository teaches **Azure Functions with Python**, one small step at a
time. It is written for readers who are new to *both* Python and Azure: every
command is shown, and every generated file is explained in plain language in
the [chapters](docs/).

## What this teaches (so far)

| Chapter | What you learn |
|---------|----------------|
| [01 — Scaffold the project](docs/01-scaffold-project.md) | Create an Azure Functions project with the official CLI, run an HTTP function locally, and understand every file that was generated |
| [02 — Inside the entry point](docs/02-entry-point.md) | Read `function_app.py` line by line, add a second HTTP function by hand, and watch routes map URLs to handlers |
| [03 — Configuration & settings](docs/03-configuration.md) | Feed behavior from `local.settings.json` through environment variables, learn restart semantics, and keep secrets out of git |
| [04 — Testing & debugging locally](docs/04-local-testing-and-debugging.md) | Run `func start` with curl smoke checks, debug with VS Code `launch.json`, and 8 pytest tests across 3 modules |
| [05 — REST API endpoints](docs/05-rest-api.md) | Multiple HTTP endpoints (GET/POST, path/query params, JSON bodies, status codes, error handling) around a small in-memory demo domain |
| [06 — Third-party dependencies](docs/06-third-party.md) | Add a real third-party package (`requests`) from PyPI, update `requirements.txt`, and demonstrate the package's functionality inside an Azure Functions handler |
| [07 — Triggers & bindings](docs/07-triggers-and-bindings.md) | Timer trigger + queue/blob storage bindings using Azurite emulator locally |
| [08 — Logging & monitoring](docs/08-logging-and-monitoring.md) | Structured logging patterns, log levels, Application Insights wiring (verified live at deploy time) |

Later chapters will add storage, timers, deployment to Azure, and more — each
one building on the previous chapter's working project.

## Prerequisites

- **Python 3.11**, available as the command `python3.11`
  (check: `python3.11 --version`; this tutorial was built and verified with
  3.11.16).
- **Azure Functions Core Tools 4.x**, the command `func`
  (check: `func --version`; verified with 4.13.0).
- A macOS or Linux-style shell. On Windows, use PowerShell and adapt the
  shell-specific commands (`source .venv/bin/activate` becomes
  `.venv\Scripts\Activate.ps1`; paths use `\` instead of `/`).
- `curl` for the smoke request (or any browser).
- You do **not** need an Azure account or Azurite for chapter 01 — everything
  runs on your machine.

## Setup and run (chapter 01)

```bash
# 1. Get the code and enter the folder
git clone <this-repo>
cd azure-functions-with-python

# 2. Create an isolated Python environment ("venv") inside the project
python3.11 -m venv .venv
source .venv/bin/activate

# 3. Install the pinned dependencies
pip install -r requirements.txt

# 4. Create your personal local settings file (never committed — see chapter)
cp local.settings.json.example local.settings.json

# 5. Start the local Functions host
func start
```

With the host running, open
<http://localhost:7071/api/HttpExample?name=YourName> in a browser, or:

```bash
curl "http://localhost:7071/api/HttpExample?name=YourName"
```

You should see: `Hello, YourName. This HTTP triggered function executed successfully.`

The app has a second function from chapter 02 onward — try the route with a
name in the path:

```bash
curl "http://localhost:7071/api/greet/YourName"
```

You should see: `Hello, YourName! This response came from the Greet function.`

From chapter 03 onward there is a third function whose greeting word comes
from configuration (`GreetingWord` in `local.settings.json`):

```bash
curl "http://localhost:7071/api/configured-greeting"
```

You should see: `CHANGE_ME! This response came from the ConfiguredGreeting function.`
(the value from your settings file — `Hello` if the setting is absent).

From chapter 04 onward there is a pytest unit test suite: run `pytest` from the
project root and expect 8 tests across 3 modules to pass (ruff green, func start
smoke check green).

From chapter 05 onward there is a minimal REST API with two functions around a
small in-memory demo domain:

```bash
curl "http://localhost:7071/api/tasks"
```
Returns the current task list (JSON array).

```bash
curl -X POST "http://localhost:7071/api/tasks" -H "Content-Type: application/json" -d '{"title":"Buy milk"}'
```
Creates a new task (JSON body, status 201).

From chapter 06 onward there is a fourth function that demonstrates a real third-party package:

```bash
curl "http://localhost:7071/api/external-data"
```

You should see: a JSON payload sourced from the `requests` package (see chapter 06 for the full response format).

From chapter 08 onward there is structured logging and Application Insights wiring:

- **Structured log format**: `[ISOtimestamp] LEVEL - Function: <func_name> - Correl: <correlation_id> - <message>` — consistent across all handlers; every log statement includes timestamp, level, function name, and optional correlation ID for trace correlation
- **Log levels**: Configurable via `LOG_LEVEL` environment variable (default: `INFO`); supports `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`
- **Correlation ID**: UUID generated per function execution via `set_correlation_id()`; propagates through all log statements, enabling trace correlation across related function calls in production
- **Application Insights**: After deployment, all log entries appear in the Azure portal's Application Insights dashboard within 5 seconds; exception stack traces and correlation IDs are captured; instrumentation key is read from application settings (never hard-coded in source)

```bash
curl "http://localhost:7071/api/HttpExample?name=YourName"
```
Returns the usual response, and the request log entry is visible in Application Insights within seconds.

From chapter 08 onward the `LOG_LEVEL` environment variable controls which log messages are emitted (see chapter 08 for details).

From chapter 07 onward there are two additional functions that demonstrate triggers & bindings:

- **`TimerExample`** — fires every 5 minutes (`0 */5 * * *`), writes a message to the `outgoing` queue and a blob to `samples-workitems/{rand-guid}`
- **`QueueExample`** — a queue trigger that logs message bodies when a message appears on the `outgoing` queue

Both use the Azurite local emulator (constitution IV); no Azure account or billable resources are needed at this stage.

Stop the host with `Ctrl-C`.

## Cloud deployment

Not yet — everything above runs locally on your machine. Deploying to Azure
arrives in a later chapter, which will also cover what it costs and how to
clean up afterwards.

## Cleanup

Nothing to clean up yet: no cloud resources have been created, and stopping
the host (`Ctrl-C`) is all there is to do. Later chapters that create billable
Azure resources will come with their own cleanup instructions.
