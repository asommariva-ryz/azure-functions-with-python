# Research: REQ-06 Third-Party Dependencies

## Decisions

- **Package choice**: `requests` — the most universally recognized Python package for making HTTP requests, easy to install via pip from PyPI, and its GET functionality is intuitive to demonstrate in an Azure Function.
- **Route name**: `external-data` — clear, descriptive name communicating the function fetches external data using `requests`.
- **Response format**: JSON — the most structured and verifiable response format for demonstrating the package's capability.
- **API endpoint**: `GET /api/external-data` — serves the `ExternalData` function handler.
- **Timeout**: 5 seconds (`timeout=5`) on `requests.get()` to prevent hanging requests.
- **Error handling**: `try/except requests.exceptions.RequestException` — isolates network failures to the new function; the host and other functions continue working.

## Rationale

The `requests` package is the de facto standard Python HTTP client. Using it in an Azure Functions handler demonstrates the complete workflow: installing a PyPI package, declaring it in `requirements.txt`, importing it in code, and calling its `get()` method with proper timeout and error handling. The 5-second timeout strikes a balance between responsiveness and allowing sufficient time for the external API to respond. The `try/except` pattern around `requests.get()` is the beginner-friendly approach: the function handler imports `requests` at module level (which succeeds if the package is installed), but the `requests.get()` call only fails at request time when the network or external API is unavailable.

## Alternatives Considered

- **`urllib.request`** (standard library): No pip install needed, but more verbose API, no timeout parameter on `urlopen` without additional code, and less familiar to beginners. Chosen against because the chapter's primary goal is demonstrating a third-party package, not standard-library usage.
- **`httpx`**: Modern, async-friendly HTTP client. Chosen against because it's less universally installed than `requests` and introduces async concepts not yet covered in the tutorial.
- **`aiohttp`**: Async HTTP client for async Azure Functions. Chosen against because the tutorial uses the synchronous programming model (v2 Python), and adding async would require significant refactoring beyond the chapter's scope.

## Azure Functions `requests` Flow

1. `function_app.py` has `import requests` at the top of the file — this import succeeds at host startup if `requests` is installed in the venv.
2. The `ExternalData` handler function calls `requests.get("https://httpbin.org/get", timeout=5)` on each request.
3. `response.json()` parses the HTTPbin JSON payload.
4. The function wraps the data in `{"source": "requests", "fetched": ...}` and returns it as `func.HttpResponse` with `mimetype="application/json"`.
5. If `requests.get()` raises `requests.exceptions.RequestException` (including connection errors, timeouts, DNS failures), the `except` block returns `{"source": "requests", "error": "..."}` with HTTP 200, so the host stays running and other functions are unaffected.

## Verification Gates (Research-Backed)

- `ruff check .` — `import requests` at module level is flagged as a potential issue by some linters, but in Azure Functions the worker process persists across requests, so the import cost is paid once. Ruff is configured to allow this pattern (or the import is placed where ruff's check is suppressed with a justified comment).
- `ruff format --check .` — no formatting changes needed; `requests` import follows the project's existing style.
- `pytest` — green; the project may have no tests yet, which is fine for this chapter. If tests are added for `ExternalData`, they would mock `requests.get()`.
- `func start` + `curl "http://localhost:7071/api/external-data"` — returns documented JSON payload as shown in section 3.2 of `docs/06-third-party.md`.