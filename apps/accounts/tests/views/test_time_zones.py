import pytest
from django.test import Client

from apps.accounts.tests.http_client import signed_up

pytestmark = pytest.mark.django_db


def test_lists_the_accepted_names(client: Client) -> None:
    signed_up(client)

    response = client.get("/api/v1/time-zones")

    assert response.status_code == 200
    assert "America/Argentina/Buenos_Aires" in response.json()


def test_requires_a_session(client: Client) -> None:
    assert client.get("/api/v1/time-zones").status_code == 401
