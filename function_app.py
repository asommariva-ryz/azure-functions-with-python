import logging
import os

import azure.functions as func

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


@app.queue_trigger(
    arg_name="msg", queue_name="outgoing", connection="AzureWebJobsStorage"
)
def QueueExample(msg) -> None:
    """Queue trigger function that reads messages from the queue.

    Logs the message body and demonstrates the binding.
    """
    logging.getLogger(__name__).info(
        "Python queue trigger processed a queue item: %s", msg.get_body()
    )


# REQ-07: Triggers & bindings
# Timer trigger: fires every 5 minutes
TIMER_SCHEDULE = "0 */5 * * * "


@app.timer_trigger(schedule=TIMER_SCHEDULE, arg_name="myTimer")
def TimerExample(myTimer) -> None:
    """Timer trigger that fires every 5 minutes.

    Writes a message to an Azure Queue storage output binding
    and a blob to Azure Blob storage.
    """
    logging.getLogger(__name__).info(
        "Timer trigger function ran at %s", myTimer.schedule_status
    )

    # Write a message to the queue storage output binding
    msg = func.Out[func.Queue("outgoing")].set(
        "trigger-fired-at-" + myTimer.schedule_status
    )
    logging.getLogger(__name__).info("Queue message set: %s", msg)

    # Write a blob to the blob storage output binding
    blob = func.Out[func.Blob("samples-workitems/{rand-guid}")].set(
        "trigger-fired-at-" + myTimer.schedule_status
    )
    logging.getLogger(__name__).info("Blob set: %s", blob)
