from unittest import mock

import pytest
from django.db import OperationalError
from django.test import Client
from django.test.utils import override_settings


@pytest.mark.django_db
@override_settings(GIT_SHA="abc1234")
def test_healthz_returns_status_and_version() -> None:
    response = Client().get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "abc1234"}


@override_settings(GIT_SHA="abc1234")
def test_healthz_returns_503_when_database_is_down() -> None:
    with mock.patch("nilda.health.connection.cursor", side_effect=OperationalError):
        response = Client().get("/healthz")

    assert response.status_code == 503
    assert response.json() == {"status": "error", "version": "abc1234"}


def test_healthz_rejects_post() -> None:
    assert Client().post("/healthz").status_code == 405
