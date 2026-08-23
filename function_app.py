import json
import logging
import os

import azure.functions as func
import requests

logger = logging.getLogger(__name__)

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


@app.route(route="external-data", auth_level=func.AuthLevel.ANONYMOUS)
def ExternalData(req: func.HttpRequest) -> func.HttpResponse:
    try:
        response = requests.get("https://httpbin.org/get", timeout=5)
        data = response.json()
        return func.HttpResponse(
            json.dumps(
                {
                    "source": "requests",
                    "fetched": data,
                }
            ),
            mimetype="application/json",
        )
    except requests.exceptions.RequestException as e:
        return func.HttpResponse(
            json.dumps(
                {
                    "source": "requests",
                    "error": str(e),
                }
            ),
            mimetype="application/json",
            status_code=200,
        )
