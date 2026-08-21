# Data Model: REQ-04 Local Testing & Debugging

**Entities** (no persistent data; all in-memory / process state):

- **HttpRequest** (azure.functions): constructed as `func.HttpRequest(method, url, *, headers=None, params=None, route_params=None, body=b"")`; `body` is required keyword-only bytes; fields: method, url, headers, params, route_params, body.
- **HttpResponse** (azure.functions): constructed by handler return; fields: status_code, body (bytes), headers; access body via `get_body().decode()`.
- **Test request helper** (conftest.py): `make_request(method="GET", url="/api/test", route_params=None, body=b"")` fills defaults; each test passes only overrides.
- **pytest config**: `pytest.ini` or `pyproject.toml` with `addopts = -q` (quiet); no async plugins.
- **VS Code launch.json**: portable config with `"type": "azureFunctions"`, `"request": "launch"`, `"name": "Azure Functions Debug"`; `"program": "func host start"`; `"console": "integratedTerminal"`; no absolute paths.

**Tracked-file invariant**: no real secrets in tracked files; pytest tests use monkeypatch of `os.environ` only.

**Chapter document**: `docs/04-testing-debugging.md` — prose only; no new data structures.