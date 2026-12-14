from typing import Any

import pytest
from django.test import Client

from apps.accounts import services
from apps.accounts.public.testing import AssertIsolated, MemberClient

pytestmark = pytest.mark.django_db

PASSWORD = "correct-horse-battery"
SIGN_UP = {"email": "ana@example.com", "password": PASSWORD, "household_name": "Home"}


def post(client: Client, path: str, body: dict[str, Any] | None = None) -> Any:
    token = client.cookies.get("csrftoken")
    return client.post(
        f"/api/v1{path}",
        body or {},
        content_type="application/json",
        headers={"X-CSRFToken": token.value} if token else {},
    )


def patch(client: Client, path: str, body: dict[str, Any]) -> Any:
    token = client.cookies.get("csrftoken")
    return client.patch(
        f"/api/v1{path}",
        body,
        content_type="application/json",
        headers={"X-CSRFToken": token.value} if token else {},
    )


@pytest.fixture
def client() -> Client:
    client = Client(enforce_csrf_checks=True)
    assert client.get("/api/v1/auth/csrf").status_code == 204
    return client


def test_sign_up_logs_the_owner_into_a_new_household(client: Client) -> None:
    response = post(client, "/auth/signup", SIGN_UP)

    assert response.status_code == 201
    household_id = response.json()["household"]["id"]
    assert response.json() == {
        "email": "ana@example.com",
        "language": "en",
        "household": {"id": household_id, "name": "Home"},
    }
    assert client.get("/api/v1/auth/me").json() == response.json()
    detail = client.get(f"/api/v1/households/{household_id}").json()
    assert [(m["email"], m["role"]) for m in detail["members"]] == [
        ("ana@example.com", "owner")
    ]


def test_sign_up_with_a_taken_email_conflicts(client: Client) -> None:
    services.sign_up("ana@example.com", PASSWORD, "Home")

    assert post(client, "/auth/signup", SIGN_UP).status_code == 409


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
    services.sign_up("ana@example.com", PASSWORD, "Home")
    credentials = {"email": "Ana@example.com", "password": PASSWORD}

    assert post(client, "/auth/login", credentials).status_code == 200
    assert client.get("/api/v1/auth/me").status_code == 200
    assert post(client, "/auth/logout").status_code == 204
    assert client.get("/api/v1/auth/me").status_code == 401


def test_log_in_with_a_wrong_password_is_unauthorized(client: Client) -> None:
    services.sign_up("ana@example.com", PASSWORD, "Home")
    credentials = {"email": "ana@example.com", "password": "wrong"}

    assert post(client, "/auth/login", credentials).status_code == 401


@pytest.mark.parametrize("path", ["/auth/signup", "/auth/login", "/auth/logout"])
def test_posts_without_a_csrf_token_are_forbidden(path: str) -> None:
    response = post(Client(enforce_csrf_checks=True), path, SIGN_UP)

    assert response.status_code == 403


@pytest.mark.parametrize("path", ["/auth/me", "/households/1"])
def test_reads_require_a_session(client: Client, path: str) -> None:
    assert client.get(f"/api/v1{path}").status_code == 401


def test_another_households_url_is_not_found(
    member_client: MemberClient, assert_isolated: AssertIsolated
) -> None:
    client, own = member_client("ana@example.com", "Home")
    _, other = member_client("bob@example.com", "Other")

    assert_isolated(client, "/api/v1/households/{id}", own.id, other.id)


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
