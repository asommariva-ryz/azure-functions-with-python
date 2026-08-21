# Chapter 01 — Scaffold your first Azure Functions project

In this chapter you create a working Azure Functions project on your own
machine, start it locally, and call your first function over HTTP. Along the
way we explain **every command you type** and **every file that appears**, so
nothing feels like magic.

By the end you will have:

- a project created by the official Azure CLI tooling,
- one HTTP function that answers `Hello, <name>. …` when you visit its URL,
- an isolated Python environment that cannot break other projects,
- and a mental map of what each file is for.

No Azure account is needed: everything here runs on your computer.

---

## 0. Before you start: check your tools

Two programs do all the work in this chapter. Check both before continuing:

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

**What just happened**

- `python3.11 --version` runs the Python interpreter and prints its version.
  We pin this tutorial to Python **3.11** (we verified everything on
  3.11.16). On many Macs the plain `python3` command is an older version
  macOS ships with (3.9.x) — that's why we always type `python3.11`
  explicitly.
- `func` is **Azure Functions Core Tools**, the official command-line tool
  for creating and running Azure Functions projects locally. Version 4.x is
  what this tutorial uses.

> If either check fails, install the missing tool first — see the README's
> prerequisites section.

---

## 1. Create the project with the official tooling

From inside the repository root (the folder containing this chapter's repo
files), run:

```bash
func init . --python --worker-runtime python
```

```text
The new Python programming model is generally available. Learn more at https://aka.ms/pythonprogrammingmodel
Writing requirements.txt
Writing function_app.py
.gitignore already exists. Skipped!
Writing host.json
Writing local.settings.json
Writing /…/azure-functions-with-python/.vscode/extensions.json
```

**What just happened**

- `func init` scaffolds ("initializes") a new Azure Functions project.
- The dot (`.`) means "right here, in the current folder".
- `--python --worker-runtime python` tells it twice, in two different flags,
  that this is a Python project. Being explicit matters: without the flags,
  `func init` starts an interactive questionnaire that can hang a script or
  a terminal that isn't attached to a keyboard.
- The first log line announces that the *new Python programming model* is
  available — that's the model we're getting; more on it below.

### What `func init` created

| File | What it is |
|------|------------|
| `function_app.py` | **The entry point of your app.** All your functions are declared in this file. Right now it only creates the empty `app` object. |
| `host.json` | Configuration for the *Functions host* — the local web server that will run your functions. You rarely touch this. |
| `local.settings.json` | Your personal local settings (app settings for local runs). **Never committed to git** — see §4. |
| `requirements.txt` | The list of Python packages the project needs. |
| `.vscode/extensions.json` | Suggests the Azure Functions extension if you open the project in VS Code. Harmless if you use another editor. |

Note the line `.gitignore already exists. Skipped!`: this repository already
had a curated `.gitignore`, and `func init` politely left it alone.

---

## 2. Add your first function

A project with zero functions does nothing. Ask Core Tools to add the
standard starter HTTP function:

```bash
func new --name HttpExample --template "HTTP trigger" --language python --authlevel anonymous
```

```text
The function "HttpExample" was created successfully from the "HTTP trigger" template.
```

**What just happened**

- `func new` adds one function to the existing project.
- `--name HttpExample` names the function (and, as you'll see, its URL path).
- `--template "HTTP trigger"` picks the starter code for a function that runs
  when an HTTP request arrives.
- `--authlevel anonymous` means anyone can call the URL without a key. That
  sounds scary, but locally Core Tools doesn't enforce keys anyway, and when
  we deploy in a later chapter we'll revisit this setting properly.
- The explicit flags again avoid interactive prompts that never finish when
  no human is typing.

### Where did the function go? (the v2 programming model)

Open `function_app.py`. Two things changed:

1. The file now contains `app = func.FunctionApp()` — the single `app`
   object every function hangs off.
2. A decorated function was appended:

```python
@app.route(route="HttpExample", auth_level=func.AuthLevel.ANONYMOUS)
def HttpExample(req: func.HttpRequest) -> func.HttpResponse:
    ...
```

This is the **v2 programming model**: functions are declared with Python
*decorators* (the `@app.route(...)` line) directly in `function_app.py`.
There is no per-function folder and no `function.json` — those belong to the
older v1 model you may see in older tutorials. Every later chapter builds on
this exact pattern:

- entry point: `function_app.py`,
- declaration: a decorator above a plain Python function,
- route: `"HttpExample"` → the URL path `/api/HttpExample`.

> **One honest footnote:** the raw template ships with two unused imports
> (`datetime`, `json`) and logs through Python's root logger. This repository
> runs `ruff` as a quality gate (see `requirements-dev.txt` and `ruff.toml`),
> so the committed `function_app.py` is the template *after a small tidy-up*:
> unused imports removed, imports sorted, and logging done through a module
> logger (`logger = logging.getLogger(__name__)`). The function's behavior is
> exactly what `func new` generates.

Read the handler body top to bottom: it looks for `name` in the URL query
string (then in a JSON body as fallback). If it finds a name it returns
`Hello, <name>. This HTTP triggered function executed successfully.`;
otherwise it returns a longer message asking you to pass a name.

---

## 3. Create an isolated environment and install dependencies

Python projects each get their own *"virtual environment"* (venv): a private
folder of interpreter + packages, so Project A can't break Project B.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

```text
Installing collected packages: markupsafe, werkzeug, azure-functions
Successfully installed azure-functions-1.25.0 markupsafe-3.0.3 werkzeug-3.1.8
```

**What just happened**

- `python3.11 -m venv .venv` creates the environment in a new `.venv/`
  folder using Python 3.11 specifically.
- `source .venv/bin/activate` *activates* it: from now on (in this terminal),
  typing `python` or `pip` uses the copies inside `.venv`, not any global
  ones.
- `pip install -r requirements.txt` installs exactly what the manifest
  lists. Our manifest pins `azure-functions==1.25.0` — the library that lets
  your code talk to the Functions host. Pinning (`==`) means everyone running
  this tutorial gets byte-for-byte the same versions.

You can prove the activation worked:

```bash
which python
```

```text
/Users/a.sommariva/_code/tutorials/azure-functions-with-python/.venv/bin/python
```

```bash
python --version
```

```text
Python 3.11.16
```

If `which python` does **not** point inside `.venv`, the environment isn't
active — re-run the `source` line. (Why care? See edge case 3 below.)

---

## 4. Create your personal settings file

One more small step before starting:

```bash
cp local.settings.json.example local.settings.json
```

**What just happened**

- `local.settings.json` holds per-developer settings for local runs. Ours
  contains two values: `FUNCTIONS_WORKER_RUNTIME: "python"` (tells the host
  this is a Python app) and `AzureWebJobsStorage: "UseDevelopmentStorage=true"`
  (points storage at a *local emulator*, not at any real cloud account).
- These values contain nothing secret today, but the file *can* hold secrets
  later, so git ignores it. The repository instead tracks
  `local.settings.json.example` — an identical placeholder twin. After
  cloning, every reader copies the twin to create their own real file.
  That's why the copy step exists and why it must not be skipped: without
  `local.settings.json`, `func start` fails with
  *"Can't determine project language from files"* because the runtime
  setting lives in that file.

---

## 5. Start the host and call your function

```bash
func start
```

```text
Azure Functions Core Tools
Core Tools Version:       4.13.0+dd0daba7f6fc9380ab5a74c37ad1c372740bee2e (64-bit)
Function Runtime Version: 4.1051.300.26316

[2026-08-21T13:32:20.419Z] Worker process started and initialized.

Functions:

	HttpExample:  http://localhost:7071/api/HttpExample

For detailed output, run func with --verbose flag.
```

**What just happened**

- `func start` launches the **Functions host** on your machine: a small web
  server (default address `http://localhost:7071`) plus a Python *worker
  process* that executes your code. `Worker process started and initialized.`
  confirms the Python side is ready.
- The listing shows every function the host found and its URL. Yours:
  `HttpExample: http://localhost:7071/api/HttpExample`.
- Startup takes a few seconds. Leave this terminal running!

In a **second terminal** (or a browser), call the function:

```bash
curl -i "http://localhost:7071/api/HttpExample?name=Tutorial"
```

```text
HTTP/1.1 200 OK
Content-Type: text/plain; charset=utf-8
...
Hello, Tutorial. This HTTP triggered function executed successfully.
```

And without a name:

```bash
curl -i "http://localhost:7071/api/HttpExample"
```

```text
HTTP/1.1 200 OK
...
This HTTP triggered function executed successfully. Pass a name in the query string or in the request body for a personalized response.
```

**What just happened**

- `curl -i` prints the response *including headers*. The first line,
  `HTTP/1.1 200 OK`, is the success status; the last line is the body your
  function returned.
- `?name=Tutorial` is the query string — the part after `?` that your
  handler reads with `req.params.get('name')`.
- Change `Tutorial` to your own name and the greeting follows.

Stop the host by focusing its terminal and pressing `Ctrl-C`.

> **About Azurite:** you may notice health-check log lines mentioning
> `webjobs.storage` being *Unhealthy*. The settings point storage at the
> local Azurite emulator, which isn't running — and doesn't need to be yet.
> An HTTP-only app like ours serves requests fine without it. Storage
> chapters will start Azurite when they actually need it.

---

## 6. When things go wrong (three common situations)

### Edge case 1 — the port is already taken

If you start a second `func start` while one is already running:

```bash
func start
```

```text
Port 7071 is unavailable. Close the process using that port, or specify another port using --port [-p].
```

Fixes: stop the other process (usually an earlier `func start` — `Ctrl-C`),
or run on another port:

```bash
func start --port 7072
```

```text
	HttpExample:  http://localhost:7072/api/HttpExample
```

…and use `:7072` in your curl/browser URLs.

### Edge case 2 — the wrong Python version

Setup commands fail fast or behave oddly when they run under an unexpected
interpreter. Before creating the venv, always confirm:

```bash
python3.11 --version
```

```text
Python 3.11.16
```

If that errors ("command not found"), install Python 3.11 first — don't
substitute whatever `python3` points at; on stock macOS that's 3.9.x, which
this tutorial doesn't target. If things are already muddled, delete `.venv/`
and recreate it with the right interpreter.

### Edge case 3 — packages installed outside the venv

If you run `pip install` *without* activating `.venv` first, packages land in
some global location. Symptoms range from "module not found" when the host
starts to subtle version mismatches. Prevention is mechanical:

```bash
source .venv/bin/activate   # activate first…
which python                # …then verify it points into .venv
pip install -r requirements.txt
```

### The harmless "Python 3.9 reached EOL" log line

Depending on how your shell is set up, `func start` may print:

```text
[2026-08-21T13:34:07.365Z] Python 3.9 reached EOL on 2025-10. Please upgrade to a supported version: aka.ms/supported-python-versions
```

Don't panic: Core Tools probes the *system* `python3` on your `PATH` (on a
stock Mac that's 3.9.6), even though your project actually runs on the
`.venv` interpreter. Verify which interpreter your shell is using with
`which python` inside the activated venv — if it ends in `.venv/bin/python`,
you're fine, and the warning line can be ignored for this tutorial.

---

## 7. Every file in this repository, explained

Run `git ls-files` to list everything git tracks. Here's what each one is
for at this stage:

**Project files (created this chapter)**

| File | Purpose |
|------|---------|
| `function_app.py` | Entry point; `app = func.FunctionApp()` + one decorated handler per function |
| `host.json` | Host configuration (schema version, extension bundle) |
| `local.settings.json.example` | Placeholder twin of your personal settings; copy it to `local.settings.json` |
| `requirements.txt` | Pinned runtime dependencies (`azure-functions==1.25.0`; commented OpenTelemetry block saved for later chapters) |
| `requirements-dev.txt` | Pinned developer-only tools (`ruff==0.16.4`, our lint/format gate) |
| `ruff.toml` | Configuration for the ruff gate (keeps tutorial prose out of code checks) |
| `.python-version` | Pins the exact interpreter: `3.11.16` |
| `.gitignore` | Keeps secrets, venvs, caches and emulator data out of git |
| `.vscode/extensions.json` | Editor extension recommendation |

**Tutorial & guidance files**

| File | Purpose |
|------|---------|
| `README.md` | Tutorial entry point: what this teaches, prerequisites, setup/run |
| `docs/01-scaffold-project.md` | This chapter |
| `AGENTS.md` | Notes for AI coding assistants working on this repo (layout, rules, commands) |
| `REQUIREMENTS.md` | The backlog of tutorial requirements this repo grows through |

**Spec-kit infrastructure (how the tutorial itself is planned)**

| Path | Purpose |
|------|---------|
| `.specify/` | Spec-kit templates and the workspace constitution |
| `specs/001-scaffold-project/` | This feature's spec, plan, research, tasks, contract, quickstart |
| `.opencode/` | Local agent configuration |

Files you will have locally but git ignores: `.venv/` (your environment),
`local.settings.json` (your personal settings), `__pycache__/`,
`.python_packages/`, Azurite data folders.

---

## Recap

You created a Function App with the official CLI, understood the v2
programming model (`function_app.py` + decorators), built an isolated
environment, ran the host locally, called your function over HTTP, and learned
how to recover from the three most common beginner snags. Later chapters add
real behavior to this skeleton — and eventually deploy it to Azure.
