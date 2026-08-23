import json

from function_app import HttpExample
from tests.conftest import make_request


def test_http_example_query_param():
    """Success path: name supplied via query string."""
    req = make_request(
        method="GET", url="/api/HttpExample", params={"name": "TestName"}
    )
    resp = HttpExample(req)
    assert resp.status_code == 200
    text = resp.get_body().decode()
    assert "Hello, TestName." in text


def test_http_example_unnamed_fallback():
    """Success path: no name supplied — fallback body."""
    req = make_request(method="GET", url="/api/HttpExample")
    resp = HttpExample(req)
    assert resp.status_code == 200
    text = resp.get_body().decode()
    assert "This HTTP triggered function executed successfully." in text


def test_http_example_json_body():
    """Success path: name supplied via JSON body."""
    body = json.dumps({"name": "Body"}).encode()
    req = make_request(method="POST", url="/api/HttpExample", body=body)
    resp = HttpExample(req)
    assert resp.status_code == 200
    text = resp.get_body().decode()
    assert "Hello, Body." in text
