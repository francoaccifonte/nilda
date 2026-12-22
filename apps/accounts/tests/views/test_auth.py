import pytest
from django.test import Client

from apps.accounts.tests.http_client import (
    PASSWORD,
    SIGN_UP,
    post,
)
from apps.accounts.use_cases.sign_up import SignUp

pytestmark = pytest.mark.django_db


def test_sign_up_logs_the_owner_into_a_new_household(client: Client) -> None:
    response = post(client, "/auth/signup", SIGN_UP)

    assert response.status_code == 201
    household_id = response.json()["household"]["id"]
    membership = {
        "id": household_id,
        "name": "Home",
        "role": "owner",
        "time_zone": "America/Argentina/Buenos_Aires",
    }
    assert response.json() == {
        "email": "ana@example.com",
        "language": "en",
        "household": membership,
        "households": [membership],
    }
    assert client.get("/api/v1/auth/me").json() == response.json()
    detail = client.get(f"/api/v1/households/{household_id}").json()
    assert [(m["email"], m["role"]) for m in detail["members"]] == [
        ("ana@example.com", "owner")
    ]


def test_sign_up_with_a_taken_email_conflicts(client: Client) -> None:
    SignUp.perform_or_raise(**SIGN_UP)

    response = post(client, "/auth/signup", SIGN_UP)

    assert response.status_code == 409
    assert response.json() == {"detail": "Email already registered"}


@pytest.mark.parametrize(
    "override",
    [{"password": "123"}, {"email": "nope"}, {"household_name": "  "}],
)
def test_sign_up_rejects_invalid_input(
    client: Client, override: dict[str, str]
) -> None:
    response = post(client, "/auth/signup", SIGN_UP | override)

    assert response.status_code == 422
    assert isinstance(response.json()["detail"], str)


def test_log_in_and_log_out(client: Client) -> None:
    SignUp.perform_or_raise(**SIGN_UP)
    credentials = {"email": "Ana@example.com", "password": PASSWORD}

    assert post(client, "/auth/login", credentials).status_code == 200
    assert client.get("/api/v1/auth/me").status_code == 200
    assert post(client, "/auth/logout").status_code == 204
    assert client.get("/api/v1/auth/me").status_code == 401


def test_log_in_with_a_wrong_password_is_unauthorized(client: Client) -> None:
    SignUp.perform_or_raise(**SIGN_UP)
    credentials = {"email": "ana@example.com", "password": "wrong"}

    response = post(client, "/auth/login", credentials)

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid email or password"}


@pytest.mark.parametrize("path", ["/auth/signup", "/auth/login", "/auth/logout"])
def test_posts_without_a_csrf_token_are_forbidden(path: str) -> None:
    response = post(Client(enforce_csrf_checks=True), path, SIGN_UP)

    assert response.status_code == 403


def test_sign_up_rejects_an_email_longer_than_the_column(client: Client) -> None:
    body = SIGN_UP | {"email": "a" * 300 + "@example.com"}

    assert post(client, "/auth/signup", body).status_code == 422


@pytest.mark.parametrize(
    ("path", "override"),
    [
        ("/auth/signup", {"household_name": "a\x00b"}),
        ("/auth/login", {"email": "a\x00@example.com"}),
    ],
)
def test_nul_characters_are_rejected(
    client: Client, path: str, override: dict[str, str]
) -> None:
    assert post(client, path, SIGN_UP | override).status_code == 422


def test_sign_up_keeps_the_visitors_language(client: Client) -> None:
    response = post(client, "/auth/signup", SIGN_UP | {"language": "es-AR"})

    assert response.json()["language"] == "es-AR"
