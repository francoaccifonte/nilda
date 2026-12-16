import pytest
from django.test import Client

from apps.accounts.tests.http_client import (
    SIGN_UP,
    patch,
    post,
)

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize("path", ["/auth/me", "/households/1"])
def test_reads_require_a_session(client: Client, path: str) -> None:
    assert client.get(f"/api/v1{path}").status_code == 401


def test_the_language_can_be_changed(client: Client) -> None:
    post(client, "/auth/signup", SIGN_UP)

    response = patch(client, "/auth/me", {"language": "es-AR"})

    assert response.json()["language"] == "es-AR"
    assert client.get("/api/v1/auth/me").json()["language"] == "es-AR"


@pytest.mark.parametrize("body", [{"language": "fr"}, {}])
def test_an_unsupported_language_is_rejected(
    client: Client, body: dict[str, str]
) -> None:
    post(client, "/auth/signup", SIGN_UP)

    assert patch(client, "/auth/me", body).status_code == 422
    assert client.get("/api/v1/auth/me").json()["language"] == "en"


def test_changing_the_language_requires_a_session(client: Client) -> None:
    assert patch(client, "/auth/me", {"language": "es-AR"}).status_code == 401


def test_changing_the_language_requires_a_csrf_token(client: Client) -> None:
    post(client, "/auth/signup", SIGN_UP)
    del client.cookies["csrftoken"]

    assert patch(client, "/auth/me", {"language": "es-AR"}).status_code == 403
