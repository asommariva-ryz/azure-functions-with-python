from function_app import Greet
from tests.conftest import make_request


def test_greet_with_route_param():
    """Success path: name supplied via route parameter."""
    req = make_request(
        method="GET", url="/api/greet/Alice", route_params={"name": "Alice"}
    )
    resp = Greet(req)
    assert resp.status_code == 200
    text = resp.get_body().decode()
    assert "Hello, Alice!" in text


def test_greet_missing_route_param():
    """Fallback path: no name supplied in route parameters."""
    req = make_request(method="GET", url="/api/greet", route_params={})
    resp = Greet(req)
    assert resp.status_code == 200
    text = resp.get_body().decode()
    assert "Hello, None!" in text
