import json
import logging

import pytest
import structlog
from django.test import Client


@pytest.mark.django_db
def test_request_line_is_json_on_stdout_with_request_id(
    capsys: pytest.CaptureFixture[str],
) -> None:
    Client().get("/healthz", headers={"X-Request-ID": "rid-1"})

    lines = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    (line,) = [entry for entry in lines if entry["event"] == "request"]
    assert line["request_id"] == "rid-1"
    assert line["level"] == "info"
    assert line["timestamp"].endswith("Z")


def test_stdlib_loggers_emit_json_with_request_id(
    capsys: pytest.CaptureFixture[str],
) -> None:
    structlog.contextvars.bind_contextvars(request_id="rid-2")
    try:
        logging.getLogger("django.test").warning("hello")
    finally:
        structlog.contextvars.clear_contextvars()

    line = json.loads(capsys.readouterr().out.splitlines()[-1])
    assert (line["event"], line["level"], line["request_id"]) == (
        "hello",
        "warning",
        "rid-2",
    )


@pytest.mark.django_db
def test_invite_tokens_are_not_logged(capsys: pytest.CaptureFixture[str]) -> None:
    Client().get("/api/v1/invites/s3cret-token")

    out = capsys.readouterr().out
    assert "/api/v1/invites/[redacted]" in out
    assert "s3cret-token" not in out
