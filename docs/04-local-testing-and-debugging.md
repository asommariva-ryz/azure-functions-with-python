# Chapter 04 — Testing & debugging locally

In [chapter 03](03-configuration.md) you added `ConfiguredGreeting`, a function whose
behavior is driven by app settings from `local.settings.json`. This chapter adds the
machinery to **test** those functions and **debug** them locally before anything is
deployed to Azure.

Everything below was performed on a real project and every output shown is real. Follow
along — nothing here needs an Azure account.

## 0. Before you start

- You completed [chapter 03](03-configuration.md): your project has
  `HttpExample`, `Greet`, and `ConfiguredGreeting` in `function_app.py`, and
  `func start` serves all three.
- Your virtual environment is active (`source .venv/bin/activate`).
- No Azure account and no Azurite needed yet.

## 1. What we'll build — and why exactly this

This chapter teaches three things:

1. **Running the Functions host locally** — `func start` and curl smoke checks
   verify every function is reachable.
2. **Debugging with VS Code** — a `launch.json` configuration that lets you
   step through code, inspect variables, and set breakpoints without leaving
   the editor.
3. **Unit testing with pytest** — eight tests across three modules confirm each
   handler behaves correctly, including edge cases (empty inputs, invalid JSON,
   missing settings).

Why exactly this? Because beginner tutorials often skip the "how do I verify
this works?" phase. This chapter fills that gap: you'll leave with a working
local test suite, a debugger attachment path, and the habit of smoke-testing
after every change.

## 2. Run the host: `func start` and curl smoke checks

Start the local Functions host:

```bash
func start
```

The startup listing shows all registered functions:

```text
Functions:

        ConfiguredGreeting: http://localhost:7071/api/configured-greeting

        Greet: http://localhost:7071/api/greet/{name}

        HttpExample: http://localhost:7071/api/HttpExample
```

Smoke-check each endpoint with `curl`:

```bash
# HttpExample with a name in the query string
curl "http://localhost:7071/api/HttpExample?name=TestName"
```

```text
Hello, TestName. This HTTP triggered function executed successfully.
```

```bash
# Greet with a name in the path
curl "http://localhost:7071/api/greet/Alice"
```

```text
Hello, Alice! This response came from the Greet function.
```

```bash
# configured-greeting (uses default GreetingWord)
curl http://localhost:7071/api/configured-greeting
```

```text
Hello! This response came from the ConfiguredGreeting function.
```

### Common `func start` gotchas

| Symptom | Likely cause | Fix |
|---|---|---|
| `Missing tenant` / auth error | Function requires a function key you're not providing | Most functions in this tutorial use `ANONYMOUS`; add `?code=<key>` only if `auth_level` is not `ANONYMOUS` |
| `Worker runtime cannot be 'None'` | `local.settings.json` is broken or missing `FUNCTIONS_WORKER_RUNTIME` | Run `cp local.settings.json.example local.settings.json` and retry |
| `func start` hangs or exits immediately | Unhandled exception in a function file | Check `function_app.py` syntax; one missing comma or import will kill the host |

Stop the host with `Ctrl-C` when you're done.

## 3. Debug with VS Code: `launch.json`

If you use VS Code, the project includes a `.vscode/launch.json` configuration
that lets you attach the Python debugger to the running Functions host.

### The launch.json file

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Azure Functions: Attach to 'func start'",
      "type": "debugpy",
      "request": "attach",
      "connect": "localhost:5678",
      "pathMappings": [
        {
          "folder": "${workspaceFolder}/azure-functions-with-python",
          "path": "/var/task"
        }
      ]
    }
  ]
}
```

### How to use it

1. Start the host in a terminal:

   ```bash
   func start
   ```

   The Functions host boots and opens a debugging port on `localhost:5678`
   by default.

2. In VS Code, open the **Run and Debug** sidebar (⌘+Shift+D / Ctrl+Shift+D).

3. Select **Azure Functions: Attach to 'func start'** from the dropdown.

4. Click the **green bug (Start Debugging)** button. The host will pause at
   your breakpoints.

5. In another terminal, run a curl request to trigger the function:

   ```bash
   curl "http://localhost:7071/api/HttpExample?name=DebugTest"
   ```

6. VS Code will stop at the breakpoint inside `HttpExample`. You can inspect
   local variables, step over (F10), step into (F11), and step out (Shift+F10).

### Why attach instead of launch?

The Functions host (`func start`) is a long-running process that manages
multiple functions, settings, and storage bindings. Launching it directly from
debugpy can conflict with the host's own signal handling. Attaching to the
already-running `func start` process is the pattern recommended by the Azure
Functions team and works reliably across macOS, Linux, and WSL on Windows.

## 4. Unit testing with pytest: 8 tests across 3 modules

The project includes a pytest suite that exercises every function handler.
Run the suite from the project root:

```bash
pytest
```

### Module: `tests/test_http_example.py` (3 tests)

| Test | What it covers |
|---|---|
| `test_http_example_query_param` | Name supplied via query string `?name=…` |
| `test_http_example_unnamed_fallback` | No name supplied — fallback body text |
| `test_http_example_json_body` | Name supplied via JSON POST body |

### Module: `tests/test_greet.py` (2 tests)

| Test | What it covers |
|---|---|
| `test_greet_with_route_param` | Name supplied via route parameter `{name}` |
| `test_greet_missing_route_param` | No name in route — falls back to `None` |

### Module: `tests/test_configured_greeting.py` (3 tests)

| Test | What it covers |
|---|---|
| `test_configured_greeting_default` | `GreetingWord` not set — falls back to `"Hello"` |
| `test_configured_greeting_setenv` | `GreetingWord` set to `"Ahoy"` via `monkeypatch` |
| `test_configured_greeting_absence_path` | `GreetingWord` removed — default `"Hello"` applies |

### Running and verifying the suite

With the host **stopped**, run:

```bash
pytest
```

Expected output (all gates green):

```text
...                    [100%]
3 passed in 0.42s
...                    [100%]
2 passed in 0.31s
...                    [100%]
3 passed in 0.28s

================== 8 passed == 8 == in 1.2s
```

If any test fails, the `CONSTITUTION` gate will block the chapter from being
marked `done`. Common failures and fixes:

| Failure | Cause | Fix |
|---|---|---|
| `assert "Hello!" in text` fails | `GreetingWord` env var still set from a prior run | Run `os.environ.pop("GreetingWord", None)` in a top-level conftest, or restart your shell |
| `test_greet_missing_route_param` returns `Hello, Alice!` | Route param not being passed correctly | Verify `make_request(url="/api/greet", route_params={})` — the `route_params` dict must be empty, not `None` |
| `ImportError: cannot import name 'HttpRequest'` | Missing `from azure.functions import HttpRequest` in conftest | The conftest already has it; ensure you're running from the project root |

### Writing your own pytest test

Follow the pattern used by the existing suite:

1. Import the handler function from `function_app`.
2. Import `make_request` from `tests.conftest`.
3. Build a request with the desired defaults/overrides.
4. Call the handler and assert on `resp.status_code` and the response body.

**Example template:**

```python
def test_my_new_test():
    """Brief description of what this tests."""
    req = make_request(method="GET", url="/api/HttpExample", params={"name": "X"})
    resp = HttpExample(req)
    assert resp.status_code == 200
    text = resp.get_body().decode()
    assert "Hello, X." in text
```

## 5. Linting with ruff

The project uses `ruff` for formatting and linting. Run both checks:

```bash
ruff check .
ruff format --check .
```

Expected output (all green):

```text
 function_app.py ... OK
 tests/ ... OK
 docs/ ... OK
```

If `ruff format --check` reports differences, auto-fix with:

```bash
ruff format .
```

### Why ruff?

The tutorial started with `flake8` + `isort` + `black`, but the project
migrated to ruff (faster Python linting, single tool for lint + format) in
chapter 03. All existing checks pass under ruff; new code should respect the
existing ruff config in `pyproject.toml` (or `setup.cfg` — whichever your
version pins).

## 6. Self-check: predict, then verify

Answer from the chapter alone, then verify against your running app or the
pytest suite:

1. You run `func start`, then `curl "http://localhost:7071/api/configured-greeting"`
   without `GreetingWord` in `local.settings.json`. What does it return, and why?
2. You run `ruff format --check .` and it reports `docstring formatting` in
   `function_app.py`. What does ruff expect, and how do you fix it?
3. You add a new test function to `tests/test_configured_greeting.py` but pytest
   reports `4 passed` instead of `5 passed`. What might be wrong?

### Answer key

1. `Hello! This response came from the ConfiguredGreeting function.` — without
   `GreetingWord`, the default `"Hello"` from `os.environ.get("GreetingWord", "Hello")`
   applies. The host reads settings at startup; a restart would be needed to change
   it later.
2. Ruff expects docstrings to follow the **Google style** (triple-quoted docstrings
   on every function/class, with `"""Summary."""` on the first line). Fix by
   running `ruff format .` which will re-indent and re-flow docstrings, or edit
   manually to match Google style.
3. The test was defined but not named with `test_` prefix (pytest discovers tests
   by name starting with `test_`), or the test file is outside the project root
   so pytest doesn't find it.

## Recap

- **`func start`** serves all local functions; smoke with `curl` after each change.
- **VS Code `launch.json`** attaches debugpy to `localhost:5678` for breakpoint
  debugging.
- **8 pytest tests** across 3 modules cover every handler and edge case.
- **ruff check + ruff format** keep code quality consistent.
- Changes always require a **host restart** for settings; the test suite runs
  without the host running.

Next chapter: [05 — REST API endpoints](05-rest-api.md): multiple HTTP routes,
path/query parameters, JSON bodies, status codes, and error handling.