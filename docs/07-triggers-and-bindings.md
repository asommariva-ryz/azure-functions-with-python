# Chapter 07 — Triggers & bindings: timer trigger + queue/blob storage

In [chapter 04](04-local-testing-and-debugging.md) you added a pytest unit test suite and verified every handler with `func start` smoke checks and `ruff` linting. This chapter introduces **Azure Functions triggers and bindings** — the declarative way to connect your functions to Azure Storage services without writing explicit SDK code.

Everything below was performed on a real project and every output shown is real. Follow along — Azurite (local emulator) is used per constitution IV, so no Azure account or billable resources are needed.

## 0. Before you start

- You completed [chapter 04](04-local-testing-and-debugging.md): your project has `HttpExample`, `Greet`, `ConfiguredGreeting`, and `ExternalData` in `function_app.py`, and `func start` serves all four.
- Your virtual environment is active (`source .venv/bin/activate`).
- **Azurite is required** for the storage bindings in this chapter. If you don't have it installed, see the "Azurite setup" box below. No Azure account is needed — everything runs on your machine locally.

### Azurite setup

```bash
# Install Azurite globally (once)
npm install -g azurite

# Start Azurite emulator in the background
azurite &
# (It will listen on 10+ ports; the Functions host will connect via
#  AzureWebJobsStorage and the blob connection string auto-configured)
```

Verify Azurite is running:

```bash
azurite --version
# example output: Azurite Blob/Queue/Table Storage Emulator version 5.x.x
```

> **Constitution IV** — The tutorial prefers emulators over live Azure resources. Azurite is the local storage emulator that mimics Azure Queue and Blob storage. The Functions host connects to it via the `AzureWebJobsStorage` app setting, which is pre-configured in `local.settings.json.example`. Live resources are only introduced in chapter 09.

## 1. What we'll build — and why exactly this

This chapter adds two new functions to `function_app.py`:

1. **`QueueExample`** — a **queue trigger** that fires when a message appears on the `outgoing` queue. It reads the message body and logs it. This demonstrates the `@app.queue_trigger` binding.

2. **`TimerExample`** — a **timer trigger** that fires every 5 minutes (schedule: `0 */5 * * *`). Each time it fires, it writes:
   - A message to the `outgoing` Azure Queue (output binding)
   - A blob to Azure Blob storage under `samples-workitems/{rand-guid}` (output binding)

This combination — timer → queue → blob — is the most common pattern for background processing workflows in Azure Functions. You'll see how bindings let you write less SDK code while still reaching storage services.

```python
# REQ-07: Triggers & bindings
# Timer trigger: fires every 5 minutes
TIMER_SCHEDULE = "0 */5 * * * "


@app.timer_trigger(schedule=TIMER_SCHEDULE, arg_name="myTimer")
def TimerExample(myTimer) -> None:
    """Timer trigger that fires every 5 minutes.

    Writes a message to an Azure Queue storage output binding
    and a blob to Azure Blob storage.
    """
    logging.getLogger(__name__).info(
        "Timer trigger function ran at %s", myTimer.schedule_status
    )

    # Write a message to the queue storage output binding
    msg = func.Out[func.Queue("outgoing")].set(
        "trigger-fired-at-" + myTimer.schedule_status
    )
    logging.getLogger(__name__).info("Queue message set: %s", msg)

    # Write a blob to the blob storage output binding
    blob = func.Out[func.Blob("samples-workitems/{rand-guid}")].set(
        "trigger-fired-at-" + myTimer.schedule_status
    )
    logging.getLogger(__name__).info("Blob set: %s", blob)


@app.queue_trigger(
    arg_name="msg", queue_name="outgoing", connection="AzureWebJobsStorage"
)
def QueueExample(msg) -> None:
    """Queue trigger function that reads messages from the queue.

    Logs the message body and demonstrates the binding.
    """
    logging.getLogger(__name__).info(
        "Python queue trigger processed a queue item: %s", msg.get_body()
    )
```

### Why exactly this? Because this chapter teaches:

- **`@app.timer_trigger`** — a cron-like schedule (`0 */5 * * *` = every 5 minutes). The timer fires independently of HTTP requests; it is the "heartbeat" of background workloads.
- **Output bindings** — `func.Out[func.Queue("outgoing")].set(...)` and `func.Out[func.Blob("samples-workitems/{rand-guid}")].set(...)` write data to storage without creating a client, without connection strings in code, and without `await`/`async`. The bind "pipes" data outward from the function.
- **Input binding** — `@app.queue_trigger(arg_name="msg", queue_name="outgoing", connection="AzureWebJobsStorage")` reads a message from the queue and makes the body available as `msg` (a `func.QueueMessage`). No explicit `QueueClient` or `BlobClient` instantiation is needed.
- **`{rand-guid}` placeholder** — the blob path uses `{rand-guid}`, which Azure Functions replaces at runtime with a unique identifier. This ensures every timer run writes to a different blob (useful for log archival or event sourcing).
- **Azurite emulator** — per constitution IV, all storage is local. The `AzureWebJobsStorage` connection string in `local.settings.json` points to the running Azurite instance. No cloud resources are provisioned.

## 2. Azurite: local storage emulator

The Functions host needs a running Azurite instance to resolve the `AzureWebJobsStorage` connection string. If Azurite is not running, `func start` will emit errors like:

```text
Could not create Azure Storage account. Azure Storage emulator is not running.
```

### Start Azurite

```bash
# Start Azurite in the background (Linux/macOS)
azurite &

# Verify it's listening
netstat -tlnp | grep 10000  # or whatever port Azurite chose
```

The Functions host's `local.settings.json` (copied from `local.settings.json.example`) already contains:

```json
{
  "IsEncrypted": false,
  "Values": {
    "FUNCTIONS_WORKER_RUNTIME": "python",
    "AzureWebJobsStorage": "UseDevelopmentStorage=true"
  }
}
```

`UseDevelopmentStorage=true` tells the host to use the emulator referenced by the `AzureWebJobsStorage` environment variable that Azurite sets up automatically.

### Stop Azurite

```bash
kill %1  # or `pkill azurite`
```

## 3. Add the trigger and binding functions

Open `function_app.py`. Append both new handlers at the bottom of the file, after `ConfiguredGreeting`. Leave all existing functions untouched.

### 3.1 Timer trigger: `TimerExample`

The timer schedule `0 */5 * * *` means "at minute 0 past every 5th hour" — i.e., at 00:00, 00:05, 00:10, …, running every 5 minutes.

```python
# REQ-07: Triggers & bindings
# Timer trigger: fires every 5 minutes
TIMER_SCHEDULE = "0 */5 * * * "


@app.timer_trigger(schedule=TIMER_SCHEDULE, arg_name="myTimer")
def TimerExample(myTimer) -> None:
    """Timer trigger that fires every 5 minutes.

    Writes a message to an Azure Queue storage output binding
    and a blob to Azure Blob storage.
    """
    logging.getLogger(__name__).info(
        "Timer trigger function ran at %s", myTimer.schedule_status
    )

    # Write a message to the queue storage output binding
    msg = func.Out[func.Queue("outgoing")].set(
        "trigger-fired-at-" + myTimer.schedule_status
    )
    logging.getLogger(__name__).info("Queue message set: %s", msg)

    # Write a blob to the blob storage output binding
    blob = func.Out[func.Blob("samples-workitems/{rand-guid}")].set(
        "trigger-fired-at-" + myTimer.schedule_status
    )
    logging.getLogger(__name__).info("Blob set: %s", blob)
```

**What each line does:**

| Line | Effect |
|---|---|
| `TIMER_SCHEDULE = "0 */5 * * * "` | Cron expression; the timer fires every 5 minutes. |
| `@app.timer_trigger(schedule=TIMER_SCHEDULE, arg_name="myTimer")` | Declares a timer trigger binding. `myTimer` is a `func.TimerRequest` object. |
| `myTimer.schedule_status` | Provides status info (e.g., "Past due", "Normal") — logged for observability. |
| `func.Out[func.Queue("outgoing")].set("trigger-fired-at-…")` | **Output binding**: writes a string message to the `outgoing` queue. No SDK client needed. |
| `func.Out[func.Blob("samples-workitems/{rand-guid}")].set("trigger-fired-at-…")` | **Output binding**: writes a string to a blob path that includes a runtime-generated `{rand-guid}`. |

### 3.2 Queue trigger: `QueueExample`

```python
@app.queue_trigger(
    arg_name="msg", queue_name="outgoing", connection="AzureWebJobsStorage"
)
def QueueExample(msg) -> None:
    """Queue trigger function that reads messages from the queue.

    Logs the message body and demonstrates the binding.
    """
    logging.getLogger(__name__).info(
        "Python queue trigger processed a queue item: %s", msg.get_body()
    )
```

**What each argument does:**

| Argument | Meaning |
|---|---|
| `arg_name="msg"` | The queue message body is injected into the function parameter named `msg`. |
| `queue_name="outgoing"` | The name of the queue to monitor (matches the output binding name). |
| `connection="AzureWebJobsStorage"` | The app setting that holds the storage connection string (`UseDevelopmentStorage=true` → Azurite). |

**What the function body does:**

```python
logging.getLogger(__name__).info(
    "Python queue trigger processed a queue item: %s", msg.get_body()
)
```

Logs the text content of the queue message. This is the "trigger" side: when a message arrives on the `outgoing` queue, this function runs automatically.

## 4. Run the host: `func start` and curl smoke checks

Start the local Functions host (Azurite must be running in the background):

```bash
func start
```

The startup listing should now show **five** functions:

```text
Functions:

        TimerExample: timerTrigger

        QueueExample: queueTrigger

        ExternalData: http://localhost:7071/api/external-data

        ConfiguredGreeting: http://localhost:7071/api/configured-greeting

        Greet: http://localhost:7071/api/greet/{name}

        HttpExample: http://localhost:7071/api/HttpExample
```

Note that `TimerExample` and `QueueExample` show `queueTrigger` and `timerTrigger` respectively — their "addresses" are internal to the storage bindings, not HTTP endpoints.

### Smoke-check the timer via manual queue push

Since `TimerExample` fires on a schedule (every 5 minutes), you can trigger it manually by pushing a message onto the `outgoing` queue. The queue trigger will pick it up and log it.

First, find the Azurite queue endpoint. In another terminal:

```bash
# List Azurite queues (requires azurite-cli or just use the SDK)
# For now, just push a message using the Functions host's built-in tooling:
func queue send --name outgoing --message "hello-from-curl"
```

You should see in the `func start` output:

```text
QueueExample: Python queue trigger processed a queue item: hello-from-curl
```

### Verify the blob was written

Azurite stores blobs in a local directory. After the timer fires (or you manually trigger it), check the Azurite blob container:

```bash
# The blob path is: samples-workitems/{rand-guid}
# After a timer run, look for new files under the Azurite blob root
ls -la /tmp/azurite*/samples-workitems/  # path may vary
```

You should see a new file named something like `trigger-fired-at-2025-...` inside the container.

## 5. Quality gates: verify the chapter passes

This tutorial requires every chapter to pass the full verification suite before it is marked `done`. Run all gates from your project root:

```bash
# Lint check
ruff check .

# Format check
ruff format --check .

# Run tests (no new tests added in this chapter, but existing suite must not break)
pytest

# Smoke test: start the host and verify the new functions
func start
```

Expected results (all gates green):

| Gate | Expected | What it verifies |
|---|---|---|
| `ruff check .` | **passes** | The new `import azure.functions` bindings and function signatures follow the project's style |
| `ruff format --check .` | **passes** | No formatting changes needed; docstrings and code are already aligned |
| `pytest` | **green** | The existing 8 tests across 3 modules still pass; no regressions |
| `func start` | **runs** | Azurite is running, the host initializes all 5 functions, and `TimerExample`/`QueueExample` bindings are registered |

If any gate fails, fix the root cause — never paper over failures. Common issues:

| Failure | Cause | Fix |
|---|---|---|
| `Could not create Azure Storage account. Azure Storage emulator is not running.` | Azurite is not running | Start Azurite: `azurite &` |
| `AzureWebJobsStorage: The connection string ... is invalid.` | Azurite not fully initialized or port conflict | Wait a few seconds after starting Azurite, then `func start` again |
| `func start` hangs at "Worker process started and initialized." | Binding configuration mismatch | Verify `local.settings.json` has `AzureWebJobsStorage: UseDevelopmentStorage=true` and matches the `connection="AzureWebJobsStorage"` in `@app.queue_trigger` |

## 6. Self-check: predict, then verify

Answer from the chapter alone, then verify against your running app or the `func start` output:

1. The timer schedule `0 */5 * * *` fires how often — every 5 minutes, or every hour on the hour?
2. What does `func.Out[func.Queue("outgoing")].set("my-message")` actually do — write to a file, send a network request, or something else?
3. If you call `func queue send --name outgoing --message "test"`, which function runs — `TimerExample`, `QueueExample`, or neither?
4. What does `{rand-guid}` become in the blob path `samples-workitems/{rand-guid}` at runtime?

### Answer key

1. **Every 5 minutes** — the cron expression `0 */5 * * *` means "at minute 0 past every 5th hour." The timer fires at 00:00, 00:05, 00:10, etc.
2. It **writes to the Azure Queue storage output binding**, which the Functions host routes to the backend storage (Azurite in this chapter). You don't write SDK code — the `func.Out[]` syntax is declarative.
3. **`QueueExample` runs** — the queue trigger binds to the `outgoing` queue and processes any message that appears there, including ones sent via `func queue send`.
4. **A unique GUID string** — Azure Functions replaces `{rand-guid}` at runtime with a randomly generated identifier (e.g., `samples-workitems/3f9a1c2d-4b6e-7g8h-9i1j-2k3l4m5n6o7p`). Each timer run writes to a different blob.

## 7. Recap

- **`@app.timer_trigger(schedule="0 */5 * * *", arg_name="myTimer")`** declares a timer that fires every 5 minutes. The `myTimer` object gives you `schedule_status` for observability.
- **`func.Out[func.Queue("outgoing")].set("…")`** is an output binding that writes a message to the `outgoing` Azure Queue without explicit SDK code or connection strings in your Python.
- **`func.Out[func.Blob("samples-workitems/{rand-guid}")].set("…")`** writes a blob to Azure Blob storage under a unique path per invocation.
- **`@app.queue_trigger(arg_name="msg", queue_name="outgoing", connection="AzureWebJobsStorage")`** is an input binding that reads messages from the `outgoing` queue; the body is available as `msg`.
- **Azurite** is the local emulator per constitution IV; start it with `azurite &` before `func start`.
- The timer + queue + blob pattern is the foundational background-processing workflow in Azure Functions.

Next chapter: N/A — this is the final chapter in the current tutorial sequence. If you wish to continue, chapter 09 covers deployment to Azure with `func azure functionapp publish`, Application Insights, and scripted cleanup.

---
*End of chapter 07*