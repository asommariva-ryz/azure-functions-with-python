import os

from function_app import ConfiguredGreeting
from tests.conftest import make_request


def test_configured_greeting_default():
    """Default path: GreetingWord env var not set — falls back to 'Hello'."""
    # Ensure clean state
    os.environ.pop("GreetingWord", None)
    req = make_request(method="GET", url="/api/configured-greeting", body=b"")
    resp = ConfiguredGreeting(req)
    assert resp.status_code == 200
    text = resp.get_body().decode()
    assert "Hello!" in text


def test_configured_greeting_setenv(monkeypatch):
    """Set env var path: GreetingWord set to 'Ahoy' via monkeypatch."""
    monkeypatch.setenv("GreetingWord", "Ahoy")
    req = make_request(method="GET", url="/api/configured-greeting", body=b"")
    resp = ConfiguredGreeting(req)
    assert resp.status_code == 200
    text = resp.get_body().decode()
    assert "Ahoy!" in text


def test_configured_greeting_absence_path(monkeypatch):
    """Absence path: monkeypatch removes GreetingWord, default 'Hello' applies."""
    monkeypatch.delenv("GreetingWord", raising=False)
    req = make_request(method="GET", url="/api/configured-greeting", body=b"")
    resp = ConfiguredGreeting(req)
    assert resp.status_code == 200
    text = resp.get_body().decode()
    assert "Hello!" in text
