# Chapter 02 — Inside the entry point: `function_app.py`, decorators & routing

Chapter 01 got you a working app — but we treated `function_app.py` as a black
box: code went in, greetings came out. In this chapter you open that box. You
will add a **second** HTTP function by hand, watch the local host list and
route *both* of them, and then read the entry point file line by line until
nothing in it feels like magic.

By the end you will have:

- added a new HTTP function by typing a decorator and a plain Python function
  — no CLI command required,
- seen the host's startup listing name both functions and their URLs,
- confirmed with real requests that each URL reaches exactly one handler,
- read every line of `function_app.py` and understood what each line does,
- and formed a mental model of how the host discovers your functions and maps
  incoming URLs to them.

Everything here runs on your machine — still no Azure account needed.

---

## 0. Before you start

This chapter builds directly on chapter 01: you need the finished project from
that chapter (the repository files plus your `.venv` environment and your
`local.settings.json`). If you skipped it, do chapter 01 first — it explains
setup steps this chapter reuses without re-explaining.

Two tool checks, same as always:

```bash
python3.11 --version
```

```text
Python 3.11.16
```

```bash
func --version
```

```text
4.13.0
```

If either fails, see the README's prerequisites section.

If a `func start` from chapter 01 is still running in some terminal, stop it
now (`Ctrl-C` in that terminal) — you'll restart it in §3 with two functions
instead of one.

---

## 1. What we'll build — and why exactly this

The plan for this chapter is deliberately tiny: add **one** new HTTP-triggered
function named `Greet`, reachable at the URL path `/api/greet/{name}`, where
`{name}` is a *placeholder* — a stand-in slot in the path that gets filled by
whatever the caller types there (`/api/greet/Alice` fills it with `Alice`).

Why add anything at all to a chapter about *reading* the entry point? Because
routing — the rule that decides which handler answers which URL — is invisible
when only one route exists. With a second function you can finally *observe*
it:

- the startup listing shows **two** entries instead of one,
- two different URLs reach two different handlers,
- the `{name}` placeholder shows a URL carrying data into your code,
- and each response says which function produced it, so you can *see* the
  mapping work.

That last point matters: `Greet`'s response ends with *"This response came
from the Greet function."* — the function identifies itself, so there is never
any doubt about who answered.

This is the only change to the code in the whole chapter, and it exists solely
to make routing demonstrable. Everything else is reading and experimenting.

---

## 2. Add the Greet function by hand

Open `function_app.py` in your editor. It currently holds the `HttpExample`
function from chapter 01. Scroll to the bottom of the file, leave **two blank
lines** after the existing code (that spacing is the standard Python style for
separating top-level definitions), and type this:

```python
@app.route(route="greet/{name}", auth_level=func.AuthLevel.ANONYMOUS)
def Greet(req: func.HttpRequest) -> func.HttpResponse:
    name = req.route_params.get("name")
    return func.HttpResponse(
        f"Hello, {name}! This response came from the Greet function."
    )
```

Save the file. That's the entire change.

**What just happened**

- No CLI step this time — and that is the point. In the v2 programming model,
  a declared function is nothing more than a decorated Python function in the
  entry point file. Chapter 01 used `func new` because it conveniently writes
  template code for you; the CLI was never required.
- The `@app.route(...)` line is a **decorator**: a line starting with `@` that
  sits above a function and registers/configures it (much more in §6).
- `route="greet/{name}"` declares the URL path — lowercase `greet`, then a
  `{name}` placeholder.
- `req.route_params.get("name")` reads whatever the caller put in that
  placeholder (details in §7).
- `func new` isn't dead weight, by the way — when later chapters need other
  trigger types (timers, queues), scaffolding with `func new` will save typing.
  For a small HTTP function like this one, hand-writing is clearer.

---

## 3. Start the host and watch it find both functions

From the repository root, with `.venv` active:

```bash
source .venv/bin/activate
func start
```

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

**What just happened**

- Compare this with chapter 01: the `Functions:` listing now has **two**
  entries, one per declared function, each with its full local URL.
- The listing is alphabetical by function name — `Greet` before
  `HttpExample` — regardless of the order they appear in the file.
- `Greet`'s URL includes the literal text `{name}` — the host is telling you
  "this part of the path is a slot you fill in".
- Treat this listing as the authoritative map of what your app serves. If a
  URL is not in this list (with placeholders filled in), the app does not
  serve it. You'll test that claim in a moment.

Leave this terminal running, like last time.

---

## 4. Call every route and watch the right handler answer

Open a **second terminal** and work through this request matrix. Predict each
response before you press Enter — that habit is the whole game in routing.

**Request 1 — the old friend, with a name:**

```bash
curl -i "http://localhost:7071/api/HttpExample?name=Tutorial"
```

```text
HTTP/1.1 200 OK
Content-Type: text/plain; charset=utf-8
Date: Fri, 21 Aug 2026 14:50:16 GMT
Server: Kestrel
Transfer-Encoding: chunked

Hello, Tutorial. This HTTP triggered function executed successfully.
```

**Request 2 — same route, no name:**

```bash
curl -i "http://localhost:7071/api/HttpExample"
```

```text
HTTP/1.1 200 OK
Content-Type: text/plain; charset=utf-8
Date: Fri, 21 Aug 2026 14:50:16 GMT
Server: Kestrel
Transfer-Encoding: chunked

This HTTP triggered function executed successfully. Pass a name in the query string or in the request body for a personalized response.
```

**Request 3 — the new function, placeholder filled:**

```bash
curl -i "http://localhost:7071/api/greet/Alice"
```

```text
HTTP/1.1 200 OK
Content-Type: text/plain; charset=utf-8
Date: Fri, 21 Aug 2026 14:50:17 GMT
Server: Kestrel
Transfer-Encoding: chunked

Hello, Alice! This response came from the Greet function.
```

**Requests 4 and 5 — asking for things that don't exist:**

```bash
curl -i "http://localhost:7071/api/greet"
curl -i "http://localhost:7071/api/nosuchroute"
```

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

Both come back **404 Not Found** with an empty body. Request 4 is subtle:
`Greet` *exists*, but `/api/greet` without the name segment matches no
declared route — the `{name}` slot is mandatory, not optional.

**Request 6 — a name with a space in it:**

```bash
curl -i "http://localhost:7071/api/greet/Alice%20B"
```

```text
HTTP/1.1 200 OK
Content-Type: text/plain; charset=utf-8
Date: Fri, 21 Aug 2026 14:50:22 GMT
Server: Kestrel
Transfer-Encoding: chunked

Hello, Alice B! This response came from the Greet function.
```

**What just happened**

- Requests 1–2 went to `/api/HttpExample`, so the *host* handed them to
  `HttpExample`; request 3 went to `/api/greet/…` and reached `Greet`. Same
  server, one address — different paths select different handlers. That is
  routing.
- Request 3's body ends with *"came from the Greet function"* — the handler
  self-identifies, so you never have to guess who answered.
- Requests 4–5 returned **404**, the standard "no such resource" status code.
  No function failed: the host simply found no declared route matching those
  paths, exactly as the startup listing predicted.
- `%20` is URL-speak for a space (URLs can't contain raw spaces). The host
  decoded it before filling the `{name}` placeholder, so the handler saw
  `Alice B` — proof that the *host* extracts and cleans route values, not
  your code.
- Now look at the **first** terminal (the one running `func start`). Each
  successful request left a pair of log lines naming the handler that ran:

```text
[2026-08-21T14:50:17.917Z] Executing 'Functions.HttpExample' (Reason='This function was programmatically called via the host APIs.', Id=4728be00-fe02-4748-aa14-a9c4a2b6b3d6)
[2026-08-21T14:50:17.946Z] Executed 'Functions.HttpExample' (Succeeded, Id=4728be00-fe02-4748-aa14-a9c4a2b6b3d6, Duration=41ms)
[2026-08-21T14:50:17.984Z] Executing 'Functions.Greet' (Reason='This function was programmatically called via the host APIs.', Id=9b223239-aeb0-44b0-aaee-dd938f87bb38)
[2026-08-21T14:50:17.986Z] Executed 'Functions.Greet' (Succeeded, Id=9b223239-aeb0-44b0-aaee-dd938f87bb38, Duration=1ms)
```

  `Executing 'Functions.<Name>'` is the mapping made visible: the log names
  exactly the handler you'd predict from the URL. And notice — the two 404
  requests produced **no** `Executing` lines at all. Nothing matched, so
  nothing ran.

Stop the host with `Ctrl-C` for now; you'll restart it during the self-check.

---

## 5. The entry point file, line by line: the top half

Time to read the whole file properly. Open `function_app.py`. We'll walk it
top to bottom in three passes: this section covers the opening lines, §6 the
declaration pattern, §7 the handler bodies.

The file starts:

```python
import logging

import azure.functions as func

logger = logging.getLogger(__name__)

app = func.FunctionApp()
```

**Line by line**

- `import logging` — an **import** loads another module (a file's worth of
  reusable Python code) so you can use it here. `logging` is part of Python's
  standard library: the built-in collection of modules every Python install
  ships with. It writes timestamped messages — a program's diary.
- `import azure.functions as func` — imports the `azure.functions` **package**
  (a published, installable bundle of modules — this one arrived via
  `requirements.txt` in chapter 01) and gives it the shorter nickname `func`.
  Every `func.something` you type is really `azure.functions.something`.
- `logger = logging.getLogger(__name__)` — creates this file's personal
  diarist. `__name__` (double underscore on both sides — Python shorthand for
  "the current module's name") makes log lines traceable to *this* file.
  `HttpExample` uses `logger` on its first body line; you saw similar lines in
  the host terminal.
- `app = func.FunctionApp()` — the heart of the file. `FunctionApp()` builds
  the **app object**: the one registry to which every function in the project
  attaches itself. There is exactly one per project, created once, at the top.
  When you typed `@app.route(...)` in §2, the `app` in that line was this
  object — that's how your new function found its way into the registry.

(Why two blank lines between these statements and the functions below? Purely
convention — Python style guides ask for two blank lines around top-level
definitions. Your editor or a formatter would insert them anyway.)

---

## 6. Anatomy of a declaration: the decorator

Both functions in the file follow one identical pattern — a decorator line
glued to a plain function definition. Side by side:

```python
@app.route(route="HttpExample", auth_level=func.AuthLevel.ANONYMOUS)
def HttpExample(req: func.HttpRequest) -> func.HttpResponse:
```

```python
@app.route(route="greet/{name}", auth_level=func.AuthLevel.ANONYMOUS)
def Greet(req: func.HttpRequest) -> func.HttpResponse:
```

**What a decorator is**

A **decorator** is a line starting with `@`, immediately above a `def`, that
hands the function below it to something else for registration or wrapping.
Read `@app.route(...)` as: *"App, please take note of the function below."*
When the worker loads this file (next section!), each decorator call registers
its function — name, trigger type, route — with the `app` object from §5.
Strip the decorator off and you'd have an ordinary Python function the host
would never find.

**What the route declaration controls**

- `route="HttpExample"` — the URL path that selects this handler. The host
  automatically prefixes `/api/`, so `"HttpExample"` serves
  `/api/HttpExample`. Likewise `"greet/{name}"` serves `/api/greet/<anything>`,
  with the filled-in value available to the handler.
- `{name}` — a **route parameter**: a named placeholder in the path. Whatever
  occupies that segment of the URL becomes data for the handler (§7 shows
  where it lands).
- `auth_level=func.AuthLevel.ANONYMOUS` — who may call this URL once deployed
  to Azure: `ANONYMOUS` means anyone, no key required. Locally, Core Tools
  doesn't enforce keys either way (chapter 01 said the same); the setting
  starts mattering at deployment time.

One decorator, one function, one URL — and no two functions may claim the
same route (see edge case 3 in §9 for what happens if they do).

---

## 7. Inside a handler: reading the request, building the response

Below every decorator sits an ordinary Python function — a **handler** — that
receives one value and returns one value. Look at the signatures (the `def`
lines in §6): both take a parameter annotated `req: func.HttpRequest` and are
annotated to return `func.HttpResponse`.

- An **HTTP request** is what a browser or `curl` sends: method (`GET`),
  URL, headers, optional body. `func.HttpRequest` is a class from the
  `azure.functions` package that wraps all of that into a single object, so
  your handler receives the whole request as one variable, `req`.
- An **HTTP response** is what your code sends back: a status code and a
  body. Returning `func.HttpResponse(...)` from a handler is how your
  function answers.

The annotations (`req: func.HttpRequest`, `-> func.HttpResponse`) are **type
hints**: optional labels saying what type each value is. They don't change
behavior — they document intent for humans and editor tooling.

### How HttpExample reads its input

You met this logic in chapter 01; now you can name its parts:

```python
    name = req.params.get("name")
    if not name:
        try:
            req_body = req.get_json()
        except ValueError:
            pass
        else:
            name = req_body.get("name")
```

- `req.params` holds the **query string** values (the `?name=Tutorial` part
  of the URL). `.get("name")` looks up the entry called `name` and yields
  `None` — Python's "nothing here" value — if absent.
- If no query parameter was given, it tries the request *body* as JSON (a
  text format for structured data). The `try/except/else` block is Python's
  way of saying "attempt this; if it fails (a `ValueError` — not valid JSON),
  move on quietly."

And its two possible replies:

```python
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

The `f"..."` strings are **f-strings**: prefixed with `f`, they embed Python
expressions (here `{name}`) directly in the text. `status_code=200` is the
universal "OK" status — and note it's also the default: neither branch of
`Greet` bothers to set it.

### How Greet reads its input

Now the new function's whole body:

```python
    name = req.route_params.get("name")
    return func.HttpResponse(
        f"Hello, {name}! This response came from the Greet function."
    )
```

One line of actual logic: `req.route_params` — not `req.params` — holds the
values the host extracted from the URL's `{name}` placeholder. That's the
difference between the two functions' inputs:

| | reads from | filled by |
|--|-----------|-----------|
| `HttpExample` | `req.params` (query string) | `?name=Alice` after the `?` |
| `Greet` | `req.route_params` (route parameters) | the `{name}` slot in the path |

Then it returns an `HttpResponse` built from an f-string — no status code
(defaults to 200 OK), no explicit content type (plain text is inferred). Three
lines, and routing has become something you can demonstrate on demand.

---

## 8. How the host loads your app

You've seen the evidence; here's the story it tells. Everything below is
something you already watched happen in this chapter's terminal output — none
of it is hidden machinery.

1. **You run `func start`.** Core Tools launches the *Functions host* on your
   machine — the local web server listening on `http://localhost:7071`
   (chapter 01 introduced it).
2. **The host starts a Python worker.** A second process, the *worker*,
   running the Python interpreter from your activated `.venv`. Host and
   worker talk to each other constantly; your code only ever runs in the
   worker.
3. **The worker imports your entry point.** It loads `function_app.py` like
   any Python module — top to bottom. Importing runs the file: `logging` and
   `azure.functions` arrive, the `logger` is created, `app =
   func.FunctionApp()` builds the registry, and each `@app.route(...)`
   decorator registers its function with that registry.
4. **The worker reports the result to the host**, and the host prints the
   `Functions:` listing you saw in §3 — one line per registered function,
   with its URL. That listing is the visible end product of steps 1–3. Had
   the file contained zero valid functions, you'd see `No job functions
   found.` instead (edge case 4, next section).
5. **Each request consults the map.** When a request arrives, the host
   matches its path against the registered routes. Match: the request is
   dispatched to the worker, your handler runs, and the familiar
   `Executing 'Functions.<Name>'` line appears (§4). No match: the host
   answers `404` itself — no `Executing` line, because no handler was ever
   involved.

That's the entire journey from `func start` to a greeting in your terminal:
start server → start worker → import file → register functions → print the
map → route requests by that map. Every later chapter — settings, timers,
queues, deployment — plugs into this same loop.

---

## 9. When things go wrong (four situations worth knowing)

These were all observed live with this exact project; the messages below are
real output, not folklore.

### Edge case 1 — the port is already taken

Same as chapter 01: a second `func start` while one is running fails with
`Port 7071 is unavailable. …`. See chapter 01, edge case 1, for the fix
(stop the other process, or `func start --port 7072`).

### Edge case 2 — requesting a path nobody declared

Covered in §4: any path that matches no registered route returns **404 Not
Found** with an empty body, and produces no `Executing` log line. The startup
listing is the complete map of what exists — if it's not listed, it's not
served.

### Edge case 3 — two functions declare the same route

Routes must be unambiguous. During the writing of this tutorial, a probe
project briefly declared a second function `Duplicate` with
`route="HttpExample"`. The host refused to serve both — it reported the
conflict at startup and dropped the conflicted function:

```text
[2026-08-21T14:47:19.449Z] The 'HttpExample' function is in error: The route specified conflicts with the route defined by function 'Duplicate'.
```

The host stayed up and served the surviving function normally. Translation for
beginners: if two handlers could answer the same URL, the host couldn't know
which one you mean — so it refuses the ambiguity rather than guessing. Give
every function its own route.

### Edge case 4 — a mistake in the entry point file

Type `@app.rout(...)` instead of `@app.route(...)` and watch startup fail
loudly (another live probe, since fixed):

```text
[2026-08-21T14:48:33.606Z] Worker failed to index functions
[2026-08-21T14:48:33.606Z] Result: Failure
[2026-08-21T14:48:33.606Z] Exception: AttributeError: 'FunctionApp' object has no attribute 'rout'
...
[2026-08-21T14:48:33.607Z]   File ".../function_app.py", line 34, in <module>
[2026-08-21T14:48:33.607Z]     @app.rout(route="greet/{name}", auth_level=func.AuthLevel.ANONYMOUS)
[2026-08-21T14:48:33.607Z] AttributeError: 'FunctionApp' object has no attribute 'rout'
[2026-08-21T14:48:33.751Z] No job functions found. Try making your job classes and methods public. ...
```

*Indexing* is the worker's word for step 3 in §8 — importing the file and
registering its functions. Here the import crashed (Python raises an
`AttributeError` when you access an attribute — here `.rout` — that doesn't
exist), the traceback names the exact file and line to fix, and the host is
left with no functions: every path returns 404 until you repair the line and
restart. The lesson: error messages name the offending line — read them
before panicking.

### The harmless "Python 3.9 reached EOL" log line

Unchanged since chapter 01 — if you see it, it's Core Tools probing your
system Python, not your project's. Chapter 01's explanation applies verbatim.

---

## 10. Self-check: predict, then verify

Close the book of this chapter in your mind, start the host
(`func start`), and for each request below **write down your prediction
first** — which handler answers, and the exact response. Then `curl` and
compare. All three are answerable from this chapter alone.

1. `GET http://localhost:7071/api/greet/Priya` — which function answers, and
   what is the exact response body?
2. `GET http://localhost:7071/api/greet/Priya%20Pan` — what comes back?
3. `GET http://localhost:7071/api/greet` (you forgot the name) — status code?
   Body? And what would you look for in the `func start` terminal to *prove*
   your answer?

### Answer key

1. **`Greet`** answers (the path starts with `/api/greet/`, and that route is
   `Greet`'s alone): `200 OK` with body
   `Hello, Priya! This response came from the Greet function.`
2. The host decodes `%20` to a space before filling the placeholder, so:
   `200 OK` with body
   `Hello, Priya Pan! This response came from the Greet function.`
3. **`404 Not Found`**, empty body — `/api/greet` without the name segment
   matches no declared route. Proof in the terminal: **no**
   `Executing 'Functions.…'` line appears for this request. A 404 means the
   host found no handler, so no handler ran.

All three answers were verified against the real running app while writing
this chapter — if your observations differ, check the URL character by
character first; typos are the most common cause.

---

## Recap

You extended the entry point by hand — decorator plus plain function, no CLI —
and used the second function to make routing observable: the startup listing
maps URLs to handlers, requests prove the mapping, and 404s show its limits.
Then you read `function_app.py` end to end: imports and the module logger, the
one `app` registry, decorators declaring *who answers which URL*, handlers
turning `HttpRequest` into `HttpResponse`, and the host's load-and-route loop
tying it all together. Next chapters build on this exact file — adding
configuration, real behavior, and eventually the cloud.
