from collections.abc import MutableMapping
from typing import Any

import pytest
import structlog
from django.test import Client
from structlog.testing import capture_logs


def request_log(logs: list[MutableMapping[str, Any]]) -> MutableMapping[str, Any]:
    (line,) = [entry for entry in logs if entry["event"] == "request"]
    return line


@pytest.mark.django_db
def test_generated_request_id_is_returned_and_logged() -> None:
    with capture_logs(processors=[structlog.contextvars.merge_contextvars]) as logs:
        response = Client().get("/healthz")

    request_id = response["X-Request-ID"]
    assert len(request_id) == 32
    line = request_log(logs)
    assert line["request_id"] == request_id
    assert (line["method"], line["path"], line["status"]) == (
        "GET",
        "/healthz",
        200,
    )


@pytest.mark.django_db
def test_incoming_request_id_is_echoed_and_logged() -> None:
    with capture_logs(processors=[structlog.contextvars.merge_contextvars]) as logs:
        response = Client().get("/healthz", headers={"X-Request-ID": "abc-123"})

    assert response["X-Request-ID"] == "abc-123"
    assert request_log(logs)["request_id"] == "abc-123"


@pytest.mark.django_db
def test_invalid_incoming_request_id_is_replaced() -> None:
    response = Client().get("/healthz", headers={"X-Request-ID": "bad id\t{}"})

    assert response["X-Request-ID"] != "bad id\t{}"
    assert len(response["X-Request-ID"]) == 32


@pytest.mark.django_db
def test_request_id_does_not_leak_between_requests() -> None:
    Client().get("/healthz", headers={"X-Request-ID": "first"})

    assert "request_id" not in structlog.contextvars.get_contextvars()
