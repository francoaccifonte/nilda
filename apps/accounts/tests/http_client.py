from typing import Any

from django.test import Client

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


def signed_up(client: Client) -> int:
    """Signs Ana up on `client` and returns her household id."""
    return int(post(client, "/auth/signup", SIGN_UP).json()["household"]["id"])


def invite_from(client: Client, household_id: int) -> str:
    response = post(client, f"/households/{household_id}/invites")
    assert response.status_code == 201
    return str(response.json()["token"])


def visitor() -> Client:
    visitor = Client(enforce_csrf_checks=True)
    visitor.get("/api/v1/auth/csrf")
    return visitor


BOB = {"email": "bob@example.com", "password": PASSWORD}
