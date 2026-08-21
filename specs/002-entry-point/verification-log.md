# Verification Log — REQ-02 entry point

**Feature**: 002-entry-point | **Branch**: `REQ-02-entry-point` | **Date**: 2026-08-21

Evidence for SC-003 (every documented route exercised with a real HTTP request
that returned the documented response) and SC-005 (self-check answer key vs
live behavior). All commands were run on this machine, on this branch, with
the project venv active (Python 3.11.16, `func` 4.13.0, `ruff` 0.16.4).
Timestamps in captured output are UTC from the host/curl itself.

## Phase 2 — behavior proven live before any prose was written

### Host startup (`func start`, backgrounded; log captured verbatim)

```text
Azure Functions Core Tools
Core Tools Version:       4.13.0+dd0daba7f6fc9380ab5a74c37ad1c372740bee2e (64-bit)
Function Runtime Version: 4.1051.300.26316

[2026-08-21T14:50:10.839Z] Worker process started and initialized.

Functions:

	Greet:  http://localhost:7071/api/greet/{name}

	HttpExample:  http://localhost:7071/api/HttpExample

For detailed output, run func with --verbose flag.
```

Both functions listed → matches contracts/http-endpoints.md "Startup listing"
exactly (alphabetical order, full URLs including the `{name}` placeholder).

### Quickstart Scenario 2 route matrix (+ research %20 probe)

| # | Request | Observed status | Observed body | Contract match |
|---|---------|-----------------|---------------|----------------|
| 1 | `GET /api/HttpExample?name=Tutorial` | `HTTP/1.1 200 OK` | `Hello, Tutorial. This HTTP triggered function executed successfully.` | ✅ |
| 2 | `GET /api/HttpExample` | `HTTP/1.1 200 OK` | `This HTTP triggered function executed successfully. Pass a name in the query string or in the request body for a personalized response.` | ✅ |
| 3 | `GET /api/greet/Alice` | `HTTP/1.1 200 OK` | `Hello, Alice! This response came from the Greet function.` | ✅ |
| 4 | `GET /api/greet` | `HTTP/1.1 404 Not Found` | *(empty — `Content-Length: 0`)* | ✅ |
| 5 | `GET /api/nosuchroute` | `HTTP/1.1 404 Not Found` | *(empty — `Content-Length: 0`)* | ✅ |
| 6 | `GET /api/greet/Alice%20B` | `HTTP/1.1 200 OK` | `Hello, Alice B! This response came from the Greet function.` (space decoded) | ✅ |

Raw captures (headers + body), via `curl -s -i`:

Request 1:

```text
HTTP/1.1 200 OK
Content-Type: text/plain; charset=utf-8
Date: Fri, 21 Aug 2026 14:50:16 GMT
Server: Kestrel
Transfer-Encoding: chunked

Hello, Tutorial. This HTTP triggered function executed successfully.
```

Request 2:

```text
HTTP/1.1 200 OK
Content-Type: text/plain; charset=utf-8
Date: Fri, 21 Aug 2026 14:50:16 GMT
Server: Kestrel
Transfer-Encoding: chunked

This HTTP triggered function executed successfully. Pass a name in the query string or in the request body for a personalized response.
```

Request 3:

```text
HTTP/1.1 200 OK
Content-Type: text/plain; charset=utf-8
Date: Fri, 21 Aug 2026 14:50:17 GMT
Server: Kestrel
Transfer-Encoding: chunked

Hello, Alice! This response came from the Greet function.
```

Requests 4 and 5 (both 404, empty body):

```text
HTTP/1.1 404 Not Found
Content-Length: 0
Date: Fri, 21 Aug 2026 14:50:21 GMT
Server: Kestrel


HTTP/1.1 404 Not Found
Content-Length: 0
Date: Fri, 21 Aug 2026 14:50:22 GMT
Server: Kestrel

```

Request 6 (URL-decoding probe):

```text
HTTP/1.1 200 OK
Content-Type: text/plain; charset=utf-8
Date: Fri, 21 Aug 2026 14:50:22 GMT
Server: Kestrel
Transfer-Encoding: chunked

Hello, Alice B! This response came from the Greet function.
```

### Per-request host log lines (US3 observable mapping)

`Executing 'Functions.<Name>'` appears per request; note that requests 4–5
(the two 404s at 14:50:21–22) produced **no** Executing lines — no handler
matched, so no handler ran:

```text
[2026-08-21T14:50:17.917Z] Executing 'Functions.HttpExample' (Reason='This function was programmatically called via the host APIs.', Id=4728be00-fe02-4748-aa14-a9c4a2b6b3d6)
[2026-08-21T14:50:17.946Z] Executed 'Functions.HttpExample' (Succeeded, Id=4728be00-fe02-4748-aa14-a9c4a2b6b3d6, Duration=41ms)
[2026-08-21T14:50:17.967Z] Executing 'Functions.HttpExample' (Reason='This function was programmatically called via the host APIs.', Id=2291f829-f668-4fdc-aeb6-29eac62a494f)
[2026-08-21T14:50:17.969Z] Executed 'Functions.HttpExample' (Succeeded, Id=2291f829-f668-4fdc-aeb6-29eac62a494f, Duration=2ms)
[2026-08-21T14:50:17.984Z] Executing 'Functions.Greet' (Reason='This function was programmatically called via the host APIs.', Id=9b223239-aeb0-44b0-aaee-dd938f87bb38)
[2026-08-21T14:50:17.986Z] Executed 'Functions.Greet' (Succeeded, Id=9b223239-aeb0-44b0-aaee-dd938f87bb38, Duration=1ms)
[2026-08-21T14:50:23.006Z] Executing 'Functions.Greet' (Reason='This function was programmatically called via the host APIs.', Id=b338903e-4631-49fa-ae28-d63c19266fcd)
[2026-08-21T14:50:23.020Z] Executed 'Functions.Greet' (Succeeded, Id=b338903e-4631-49fa-ae28-d63c19266fcd, Duration=14ms)
[2026-08-21T14:50:28.904Z] Executing 'Functions.Greet' (Reason='This function was programmatically called via the host APIs.', Id=c26cc484-05aa-44f3-aaeb-62a2248d4c1b)
[2026-08-21T14:50:28.905Z] Executed 'Functions.Greet' (Succeeded, Id=c26cc484-05aa-44f3-aaeb-62a2248d4c1b, Duration=1ms)
[2026-08-21T14:50:28.919Z] Executing 'Functions.Greet' (Reason='This function was programmatically called via the host APIs.', Id=c923f80b-8380-4094-bc2d-707ebebe10cb)
[2026-08-21T14:50:28.921Z] Executed 'Functions.Greet' (Succeeded, Id=c923f80b-8380-4094-bc2d-707ebebe10cb, Duration=2ms)
[2026-08-21T14:50:28.933Z] Executing 'Functions.HttpExample' (Reason='This function was programmatically called via the host APIs.', Id=24822297-3ead-40fe-b796-9f440d9b58a9)
[2026-08-21T14:50:28.935Z] Executed 'Functions.HttpExample' (Succeeded, Id=24822297-3ead-40fe-b796-9f440d9b58a9, Duration=2ms)
```

Mapping check: 14:50:17 = requests 1–3 (2× HttpExample, 1× Greet);
14:50:23 = request 6 (Greet); 14:50:28 = self-check probes below.

### Self-check answer-key probes (Scenario 4 pre-proof)

These are the exact requests the chapter's self-check asks readers to make;
observed responses are what the answer key states:

| Request | Observed status | Observed body |
|---------|-----------------|---------------|
| `GET /api/greet/Priya` | `HTTP/1.1 200 OK` | `Hello, Priya! This response came from the Greet function.` |
| `GET /api/greet/Priya%20Pan` | `HTTP/1.1 200 OK` | `Hello, Priya Pan! This response came from the Greet function.` |
| `GET /api/HttpExample?name=Reader` | `HTTP/1.1 200 OK` | `Hello, Reader. This HTTP triggered function executed successfully.` |

Raw captures:

```text
HTTP/1.1 200 OK
Content-Type: text/plain; charset=utf-8
Date: Fri, 21 Aug 2026 14:50:27 GMT
Server: Kestrel
Transfer-Encoding: chunked

Hello, Priya! This response came from the Greet function.
```

```text
HTTP/1.1 200 OK
Content-Type: text/plain; charset=utf-8
Date: Fri, 21 Aug 2026 14:50:27 GMT
Server: Kestrel
Transfer-Encoding: chunked

Hello, Priya Pan! This response came from the Greet function.
```

```text
HTTP/1.1 200 OK
Content-Type: text/plain; charset=utf-8
Date: Fri, 21 Aug 2026 14:50:27 GMT
Server: Kestrel
Transfer-Encoding: chunked

Hello, Reader. This HTTP triggered function executed successfully.
```

### Edge-case failure modes re-proven live (chapter section 9 evidence)

Both probes ran against throwaway copies of the committed tree
(`git archive HEAD | tar -x`) modified as described, then deleted.

**Duplicate routes** — a second handler `Duplicate` declaring
`route="HttpExample"` was appended. The host did **not** crash; it reported
the conflict at startup, listed only the surviving functions, and served the
survivor:

```text
[2026-08-21T14:47:19.425Z] Worker process started and initialized.
[2026-08-21T14:47:19.449Z] The 'HttpExample' function is in error: The route specified conflicts with the route defined by function 'Duplicate'.

Functions:

	Duplicate:  http://localhost:7071/api/HttpExample

	Greet:  http://localhost:7071/api/greet/{name}
```

`curl /api/HttpExample` on this probe returned `duplicate` (the surviving
handler answered).

**Malformed declaration** — the `Greet` decorator was typo'd to
`@app.rout(...)`. The worker failed to index the app, the traceback named the
exact offending line, and every path returned 404 while the host stayed up:

```text
[2026-08-21T14:48:33.606Z] Worker failed to index functions
[2026-08-21T14:48:33.606Z] Result: Failure
[2026-08-21T14:48:33.606Z] Exception: AttributeError: 'FunctionApp' object has no attribute 'rout'
[2026-08-21T14:48:33.607Z]   File "…/probe-typo/function_app.py", line 34, in <module>
[2026-08-21T14:48:33.607Z]     @app.rout(route="greet/{name}", auth_level=func.AuthLevel.ANONYMOUS)
[2026-08-21T14:48:33.607Z] AttributeError: 'FunctionApp' object has no attribute 'rout'
[2026-08-21T14:48:33.751Z] No job functions found. Try making your job classes and methods public. …
```

(The middle traceback frames are elided here for readability; they point into
the Core Tools worker internals.) `curl` on this probe:
`/api/HttpExample` → 404, `/api/greet/Alice` → 404.

### Host cleanup after Phase 2

Host killed; verified `lsof -i :7071` empty and no orphan worker processes
(`pgrep -fl "worker.py|func start|WebHost"` → no matches). Port 7071 free.

## Phase 5 — final verification gate (definition of done)

Executed 2026-08-21 against a clean copy of committed `HEAD`
(`git archive HEAD | tar -x` into an empty temp directory — exactly what a
fresh `git clone` + checkout would contain), with its own fresh venv
(`python3.11 -m venv .venv`, Python 3.11.16, `pip install -r requirements.txt`,
`cp local.settings.json.example local.settings.json`).

### Scenario 1 — clean setup → host serves both routes ✅

Startup output from the clean copy (verbatim):

```text
Azure Functions Core Tools
Core Tools Version:       4.13.0+dd0daba7f6fc9380ab5a74c37ad1c372740bee2e (64-bit)
Function Runtime Version: 4.1051.300.26316

[2026-08-21T15:00:10.922Z] Worker process started and initialized.

Functions:

	Greet:  http://localhost:7071/api/greet/{name}

	HttpExample:  http://localhost:7071/api/HttpExample

For detailed output, run func with --verbose flag.
```

### Scenario 2 — route matrix from the clean copy ✅

| # | Request | Observed | Contract |
|---|---------|----------|----------|
| 1 | `GET /api/HttpExample?name=Tutorial` | 200 — `Hello, Tutorial. This HTTP triggered function executed successfully.` | ✅ match |
| 2 | `GET /api/HttpExample` | 200 — `This HTTP triggered function executed successfully. Pass a name in the query string or in the request body for a personalized response.` | ✅ match |
| 3 | `GET /api/greet/Alice` | 200 — `Hello, Alice! This response came from the Greet function.` | ✅ match |
| 4 | `GET /api/greet` | 404 — empty body (`Content-Length: 0`) | ✅ match |
| 5 | `GET /api/nosuchroute` | 404 — empty body (`Content-Length: 0`) | ✅ match |
| 6 | `GET /api/greet/Alice%20B` | 200 — `Hello, Alice B! This response came from the Greet function.` | ✅ match |

### Scenario 3 — chapter excerpt fidelity ✅

Scripted extraction of every fenced ```python block in
`docs/02-entry-point.md` (7 blocks), each checked as a byte-exact contiguous
substring of the clean copy's `function_app.py`:

```text
Found 7 python blocks in docs/02-entry-point.md
Block 1: EXACT MATCH (271 chars)
Block 2: EXACT MATCH (111 chars)
Block 3: EXACT MATCH (130 chars)
Block 4: EXACT MATCH (125 chars)
Block 5: EXACT MATCH (200 chars)
Block 6: EXACT MATCH (373 chars)
Block 7: EXACT MATCH (146 chars)
```

### Scenario 4 — self-check answer key vs live app ✅

Each chapter self-check request executed against the clean-copy host; every
observed response matches the chapter's answer key:

| Chapter answer key item | Request made | Observed | Match |
|-------------------------|--------------|----------|-------|
| 1. Greet answers `/api/greet/Priya`: `200`, `Hello, Priya! This response came from the Greet function.` | same URL | 200, identical body | ✅ |
| 2. `%20` decodes: `/api/greet/Priya%20Pan` → `200`, `Hello, Priya Pan! This response came from the Greet function.` | same URL | 200, identical body | ✅ |
| 3. `/api/greet` without name → `404`, empty body, **no** `Executing 'Functions.…'` log line | same URL | 404, `Content-Length: 0`; host log shows no Executing line for it (only the two preceding Greet requests logged) | ✅ |

### Scenario 5 — lint/format gates ✅

Run inside the clean copy (with `requirements-dev.txt` installed):

```text
ruff check .          → All checks passed!
ruff format --check . → 37 files already formatted
```

Both exit 0 (`docs/` excluded via `ruff.toml`; `function_app.py` included and
clean).

### Scenario 6 — secrets hygiene regression ✅

In the real repository: `git status --short` → empty (nothing uncommitted,
nothing staged); `git ls-files` contains no `local.settings.json` / `.env`;
`git check-ignore local.settings.json` confirms the real settings file stays
ignored.

### Cleanup after Phase 5 ✅

Clean-copy host killed; verified port 7071 free (`lsof -i :7071` empty) and no
orphan worker processes (`pgrep -fl "worker.py|func start|WebHost"` → no
matches). Temp probe/clean directories deleted with the temp folder.

**Result: all five quickstart scenarios green — feature done at the
verification-gate level defined by plan.md Phase 5.**

