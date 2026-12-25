import json
import logging
from uuid import UUID

from fastapi.testclient import TestClient

from backend_lambda.app import create_app
from backend_lambda.core.logger import (
    JsonFormatter,
    request_id_var,
)


def test_json_formatter():

    record = logging.LogRecord(
        name="backend.test",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="Test message",
        args=(),
        exc_info=None,
    )

    formatter = JsonFormatter()

    result = json.loads(formatter.format(record))

    assert result["level"] == "INFO"
    assert result["message"] == "Test message"


def test_request_context():

    token = request_id_var.set("request-101")

    try:
        assert request_id_var.get() == "request-101"
    finally:
        request_id_var.reset(token)


def test_request_id_header():

    client = TestClient(create_app())

    response = client.get("/api/health")

    request_id = response.headers["X-Request-ID"]

    assert UUID(request_id).version == 4


def test_unique_request_ids():

    client = TestClient(create_app())

    response1 = client.get("/api/health")
    response2 = client.get("/api/health")

    assert (
        response1.headers["X-Request-ID"]
        != response2.headers["X-Request-ID"]
    )