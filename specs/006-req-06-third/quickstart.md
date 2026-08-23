# Quickstart: REQ-06 Third-Party Dependencies

Validate that the `ExternalData` function works end-to-end by starting the Functions host and calling the new route.

## Prerequisites

- Python 3.11 activated virtual environment: `source .venv/bin/activate`
- Dependencies installed: `pip install -r requirements.txt`
- Azure Functions Core Tools: `func --version` (4.x)
- `curl` or a browser for the smoke test

## Setup

```bash
# 1. Activate the virtual environment (if not already active)
source .venv/bin/activate

# 2. Install dependencies (includes `requests`)
pip install -r requirements.txt
```

## Run the Functions host

```bash
func start
```

Expected output includes `ExternalData` in the functions list:

```
Functions:

        ExternalData: http://localhost:7071/api/external-data

        ConfiguredGreeting: http://localhost:7071/api/configured-greeting

        Greet: http://localhost:7071/api/greet/{name}

        HttpExample: http://localhost:7071/api/HttpExample
```

## Smoke test: successful request

```bash
curl "http://localhost:7071/api/external-data"
```

Expected response (formatted for readability):

```json
{
  "source": "requests",
  "fetched": {
    "args": {},
    "data": "",
    "files": {},
    "form": {},
    "headers": {
      "Accept": "*/*",
      "Host": "httpbin.org",
      "User-Agent": "python-requests/2.31.0"
    },
    "origin": "203.0.113.1",
    "url": "https://httpbin.org/get"
  }
}
```

**Verification**: The response must include `"source": "requests"` and a non-empty `fetched` object. HTTP status should be 200.

## Smoke test: network unavailable

If the machine is disconnected from the network (or the external API is down), calling the endpoint returns an error JSON:

```bash
curl "http://localhost:7071/api/external-data"
```

Expected response:

```json
{
  "source": "requests",
  "error": "HTTPSConnectionPool(host='httpbin.org', port=443): Max retries exceeded with url: /get (timeout=5.0)"
}
```

**Verification**: The response must include `"source": "requests"` and an `error` string describing the failure. HTTP status should be 200. The host and other functions remain running.

## Quality gate checklist (run from project root)

```bash
# Lint check
ruff check .

# Format check
ruff format --check .

# Run tests (if any)
pytest

# Smoke test: start the host and verify the new function
func start
# In a separate terminal, while func is running:
curl "http://localhost:7071/api/external-data"
```

## Stop the host

Press `Ctrl-C` in the terminal running `func start`.

## Notes

- No Azure account or Azurite is needed for this chapter — everything runs locally on your machine.
- The `requests` package is imported at the top of `function_app.py`; the `requests.get()` call happens at request time, not at startup. This means `func start` succeeds even if the external API is unreachable.
- The `try/except requests.exceptions.RequestException` block isolates the failure to the new function only; `HttpExample`, `Greet`, and `ConfiguredGreeting` continue to work normally.