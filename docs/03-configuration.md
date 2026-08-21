# Chapter 03 — Configuration: settings, environment variables, and secrets

In [chapter 02](02-entry-point.md) you learned how `function_app.py` declares
functions and routes. Every value in those handlers was *hard-coded* — the
greeting word "Hello" lived inside the Python source. Real applications keep
such values **outside** the code, in *configuration*, so the same code can run
in different places (your laptop, a colleague's laptop, the cloud) without
edits. This chapter adds one small function whose behavior comes entirely from
configuration, and explains the machinery that makes it work.

Everything below was performed on a real project and every output shown is
real. Follow along — nothing here needs an Azure account.

## 0. Before you start

- You completed [chapter 02](02-entry-point.md): your project has
  `HttpExample` and `Greet` in `function_app.py`, and `func start` serves
  both.
- Your virtual environment is active (`source .venv/bin/activate`).
- No Azure account and no Azurite needed yet.

## 1. What we'll build — and why exactly this

We add one new HTTP function, `ConfiguredGreeting`. It reads a setting named
**`GreetingWord`** from its *environment* — values handed to your program by
the thing that starts it (here: the Functions host). If the setting is absent,
it falls back to `"Hello"`:

```python
@app.route(route="configured-greeting", auth_level=func.AuthLevel.ANONYMOUS)
def ConfiguredGreeting(req: func.HttpRequest) -> func.HttpResponse:
    word = os.environ.get("GreetingWord", "Hello")
    return func.HttpResponse(
        f"{word}! This response came from the ConfiguredGreeting function."
    )
```

Why exactly this? Because this ~5-line handler demonstrates every mechanism
the chapter teaches:

- a **named setting** read at *request time* (not when the file loads),
- a **documented default** used when the setting is missing,
- behavior visibly driven by **configuration instead of code** — you will
  change the response without touching this file again.

Two terms before we go further:

- **App setting** — a named string value the host gives to your app. Locally
  they live in `local.settings.json`; in the cloud they are called *App
  Settings* on the Function App (chapter 09).
- **Environment variable** — the operating system's classic name→value
  store, visible to any process. The host takes each entry from the settings
  file's `Values` object and puts it into your process's environment. That is
  the whole magic trick of this chapter, and we will prove it.

## 2. Add the ConfiguredGreeting function

Open `function_app.py`. First, add one import to the top block (we need `os`,
Python's module for reading environment variables):

```python
import logging
import os

import azure.functions as func
```

Then append the handler from section 1 at the bottom of the file, below
`Greet`. Leave both existing functions untouched — their behavior is pinned by
earlier chapters and later chapters rely on it.

> **What just happened?** `os.environ` is a dictionary-like view of the
> environment variables of *this process*. `.get("GreetingWord", "Hello")`
> means: give me the value of `GreetingWord`, or `"Hello"` if no such
> variable exists. We read it inside the handler — on every request — not at
> the top of the file. That choice matters in section 4.

## 3. Where settings live locally: local.settings.json

Look at `local.settings.json.example` (committed) — readers copy it to
`local.settings.json` (gitignored, never committed):

```json
{
  "IsEncrypted": false,
  "Values": {
    "FUNCTIONS_WORKER_RUNTIME": "python",
    "AzureWebJobsStorage": "UseDevelopmentStorage=true",
    "GreetingWord": "CHANGE_ME"
  }
}
```

Three things to notice:

1. **`Values` is where app settings live.** The two keys you didn't write
   (`FUNCTIONS_WORKER_RUNTIME`, `AzureWebJobsStorage`) were generated in
   chapter 01 — the host itself reads them. Our new `GreetingWord` sits right
   next to them: to your code there is no difference between host settings
   and your settings.
2. **The example twin exists so a fresh clone works with zero edits.** Copy
   it to the real filename:

   ```bash
   cp local.settings.json.example local.settings.json
   ```

3. **Why two files?** `local.settings.json` is where real secrets will
   eventually live (connection strings, keys). Git ignores it (see
   `.gitignore`), so a careless `git add .` cannot leak credentials. The
   committed twin documents the *structure* with placeholder values like
   `CHANGE_ME`.

## 4. Run it: configuration changes behavior

Start the host:

```bash
func start
```

The startup listing now shows three functions:

```text
Functions:

        ConfiguredGreeting: http://localhost:7071/api/configured-greeting

        Greet: http://localhost:7071/api/greet/{name}

        HttpExample: http://localhost:7071/api/HttpExample
```

Call the new endpoint:

```bash
curl http://localhost:7071/api/configured-greeting
```

```text
CHANGE_ME! This response came from the ConfiguredGreeting function.
```

**What just happened?** You never wrote `CHANGE_ME` in Python. The host read
`local.settings.json` *at startup*, put `GreetingWord=CHANGE_ME` into your
process's environment, and your handler found it via `os.environ`. That is
the entire mechanism: **settings file → environment variable → `os.environ`**.

Now prove the flow goes both ways. Stop the host (`Ctrl+C`), edit
`local.settings.json`, and change the value:

```json
"GreetingWord": "Ahoy"
```

Start the host again and call the endpoint:

```text
Ahoy! This response came from the ConfiguredGreeting function.
```

### Why didn't my change apply? (restart semantics)

Try this experiment *without* restarting: while the host is running, edit
`GreetingWord` to another value, save, and call the endpoint again. Nothing
changes. The reason: **the host reads the settings file once, at startup**, and
hands the values to your already-running process. Editing the file afterwards
does not reach your code. Restart the host and the new value appears.

This is the single most common beginner confusion with app settings — now you
know both the symptom and the cause. (It is also why we read the setting
*inside* the handler: reading at request time means a restart picks up new
values without redeploying code.)

## 5. When the setting is missing: defaults

Delete the `"GreetingWord"` line from `local.settings.json` (keep the JSON
valid — mind the trailing comma!), restart, and call:

```text
Hello! This response came from the ConfiguredGreeting function.
```

The default from our code kicked in. A related observed quirk worth knowing:
an **empty string behaves like an absent setting**. Set
`"GreetingWord": ""`, restart, and you still get `Hello!` — the host does not
inject empty-valued entries as environment variables at all, so `os.environ`
never sees the key and `.get` falls back to its default.

## 6. When the settings file breaks: two failure modes

Because the host parses `local.settings.json` at startup, a broken file stops
everything *before any function exists*. Two modes we reproduced verbatim:

### Failure 1 — invalid JSON

Remove a closing brace (or any syntax error), save, and `func start`:

```text
Failed to read app settings file at '<abs-path>/local.settings.json'. Ensure it is a valid JSON file. Unexpected end of content while loading JObject. Path 'Values', line 7, position 1.
Can't determine project language from files. Please use one of [--dotnet-isolated, --dotnet, --javascript, --typescript, --python, --powershell, --custom, --go (preview)]
Worker runtime cannot be 'None'. Please set a valid runtime.
```

Read it as a cascade, top to bottom: line 1 is the real problem (unreadable
JSON); lines 2–3 are consequences (the host could not read `Values`, which
contains `FUNCTIONS_WORKER_RUNTIME`, so it no longer knows the language or
runtime). Fix the JSON, start again — nothing else needed.

### Failure 2 — valid JSON but no `Values` object

If the file parses but has no `Values` key (e.g. `{"IsEncrypted": false}`
only), you get the last two lines above without the first: same cascade,
different root cause. Lesson: the whole file is load-bearing, not just your
own keys — `FUNCTIONS_WORKER_RUNTIME` lives in `Values`, and without it the
host cannot start Python at all.

## 7. Connection strings: the other half of the file

One more concept before deployment chapters need it: a **connection string**
is a single string that carries both *where* a service lives (address) and
*permission* to use it (credentials) — for example for a storage account.
They belong in the same local settings file, under their own key:

```json
"ConnectionStrings": {
    "TutorialDb": "Server=...;Password=..."
}
```

Observed fact (verified on this toolchain): connection strings do **not**
appear flat in the environment like `Values` entries — they surface namespaced
as `ConnectionStrings:TutorialDb`. No code here uses one yet; the storage
chapter (07) will consume one via Azurite. The habit to build now: *secrets
belong in `local.settings.json` (gitignored), never in source files.*

## 8. Advanced note: shell variables win locally

One precedence rule that can bite you while debugging: if a variable with the
same name already exists in your shell environment, it **overrides** the
file's `Values` entry locally. Try it:

```bash
GreetingWord=ShellValue func start
```

…then call the endpoint: you get `ShellValue! …` even though the file says
otherwise. So if you *changed the file and nothing happened*, check your shell
for a stale export before blaming the host.

## 9. Edge case: committing the real settings file by accident

`.gitignore` prevents git from *tracking* `local.settings.json` — but only if
the file is not already tracked. If you ever `git add -f` it (or tracked it
before adding the ignore rule), git keeps tracking it despite `.gitignore`.
Un-track it while keeping your local copy:

```bash
git rm --cached local.settings.json
git commit -m "stop tracking local.settings.json"
```

Verify with `git ls-files | grep local.settings` — only the `.example` twin
should appear.

## 10. Self-check: predict, then verify

Answer from the chapter alone, then verify against your running app:

1. You rename the setting in `local.settings.json` to `GREETINGWORD` (all
   caps) and restart. What does `GET /api/configured-greeting` return, and
   why?
2. You set `"GreetingWord": "Howdy"` while the host is running and immediately
   call the endpoint. What do you get?
3. Which command shows whether git is tracking the real settings file?

### Answer key

1. `Hello! …` — environment lookups are case-sensitive; `os.environ` contains
   `GREETINGWORD` but the code asks for `GreetingWord`, so the default
   applies.
2. The old value (`CHANGE_ME` or whatever was loaded at startup) — the file
   is only read at startup; restart required.
3. `git ls-files | grep local.settings` — the real file must not appear;
   only `local.settings.json.example` should.

## Recap

- App settings live in `local.settings.json` → `Values`; the host injects
  them as **environment variables** at startup; code reads them with
  `os.environ.get(NAME, default)`.
- Changes require a **host restart**; empty-string values are not injected;
  broken JSON or a missing `Values` object prevents startup entirely (with
  distinct, readable error cascades).
- Connection strings live under `ConnectionStrings` and surface as
  `ConnectionStrings:<Alias>`; real secrets never enter git — the committed
  example twin carries placeholders only.
- In the cloud, the same named settings become **App Settings** on the
  Function App — chapter 09 will use that.

Next chapter: [04 — Testing & debugging locally](04-testing-debugging.md):
unit tests with pytest and stepping through code with a debugger.
