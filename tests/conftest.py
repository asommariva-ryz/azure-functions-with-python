# Shared request helper for test suite
# Fills defaults so each test only needs to state what matters


def make_request(**overrides):
    """Build a func.HttpRequest with sensible defaults.

    Keyword overrides replace the following defaults:
        method="GET"
        url="/api/test"
        body=b""
    """
    from azure.functions import HttpRequest

    defaults = {
        "method": "GET",
        "url": "/api/test",
        "body": b"",
    }
    defaults.update(overrides)
    return HttpRequest(**defaults)
