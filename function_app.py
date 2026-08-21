import json
import logging
import os
from datetime import datetime, timezone

import azure.functions as func

logger = logging.getLogger(__name__)

# Shared in-memory task store (constitution IV: ephemeral, lost when host stops)
_TASK_STORE: list = []

app = func.FunctionApp()


@app.route(route="HttpExample", auth_level=func.AuthLevel.ANONYMOUS)
def HttpExample(req: func.HttpRequest) -> func.HttpResponse:
    logger.info("Python HTTP trigger function processed a request.")

    name = req.params.get("name")
    if not name:
        try:
            req_body = req.get_json()
        except ValueError:
            pass
        else:
            name = req_body.get("name")

    if name:
        return func.HttpResponse(
            f"Hello, {name}. This HTTP triggered function executed successfully."
        )
    else:
        return func.HttpResponse(
            "This HTTP triggered function executed successfully. Pass a name in the query string or in the request body for a personalized response.",
            status_code=200,
        )


@app.route(route="greet/{name}", auth_level=func.AuthLevel.ANONYMOUS)
def Greet(req: func.HttpRequest) -> func.HttpResponse:
    name = req.route_params.get("name")
    return func.HttpResponse(
        f"Hello, {name}! This response came from the Greet function."
    )


@app.route(route="configured-greeting", auth_level=func.AuthLevel.ANONYMOUS)
def ConfiguredGreeting(req: func.HttpRequest) -> func.HttpResponse:
    word = os.environ.get("GreetingWord", "Hello")
    return func.HttpResponse(
        f"{word}! This response came from the ConfiguredGreeting function."
    )


@app.route(route="tasks", methods=["GET"], auth_level=func.AuthLevel.ANONYMOUS)
def ListTasks(req: func.HttpRequest) -> func.HttpResponse:
    """GET /api/tasks — return the in-memory task list.

    Optional query param ?filter=completed returns only completed tasks.
    """
    tasks = _TASK_STORE

    # Apply filter if present: ?filter=completed → only completed tasks
    filter_completed = req.params.get("filter")
    if filter_completed is not None:
        tasks = [t for t in tasks if t.get("completed") is True]

    return func.HttpResponse(
        json.dumps(tasks),
        status_code=200,
        mimetype="application/json",
    )


@app.route(route="tasks", methods=["POST"], auth_level=func.AuthLevel.ANONYMOUS)
def CreateTask(req: func.HttpRequest) -> func.HttpResponse:
    """POST /api/tasks — create a new task from a JSON body.

    Required JSON body: { "title": "string", "completed": bool (optional, default false) }
    Returns 201 with the created task, or 400 if title is missing or empty.
    """
    try:
        body = req.get_json()
    except (ValueError, TypeError):
        return func.HttpResponse(
            json.dumps({"error": "Invalid JSON body"}),
            status_code=400,
            mimetype="application/json",
        )

    title = body.get("title") if body else None
    if not title:
        return func.HttpResponse(
            json.dumps({"error": "Missing required field: title"}),
            status_code=400,
            mimetype="application/json",
        )

    completed = body.get("completed", False) if body else False
    task_id = str(len(_TASK_STORE) + 1)
    created_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    task = {
        "id": task_id,
        "title": title,
        "completed": completed,
        "created_at": created_at,
    }
    _TASK_STORE.append(task)

    return func.HttpResponse(
        json.dumps(task),
        status_code=201,
        mimetype="application/json",
    )
