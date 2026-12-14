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
    membership = {"id": household_id, "name": "Home", "role": "owner"}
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


def test_a_visitor_signs_up_through_an_invite(client: Client) -> None:
    home = signed_up(client)
    token = invite_from(client, home)
    bob = visitor()

    assert bob.get(f"/api/v1/invites/{token}").json()["household_name"] == "Home"
    response = post(bob, f"/invites/{token}/signup", BOB)

    assert response.status_code == 201
    assert response.json()["household"] == {
        "id": home,
        "name": "Home",
        "role": "member",
    }
    assert bob.get("/api/v1/auth/me").json() == response.json()
    assert bob.get(f"/api/v1/invites/{token}").status_code == 404
    assert post(visitor(), f"/invites/{token}/signup", BOB).status_code == 409


def test_an_existing_user_accepts_and_switches_households(client: Client) -> None:
    home = signed_up(client)
    token = invite_from(client, home)
    bob = visitor()
    cabin = post(bob, "/auth/signup", BOB | {"household_name": "Cabin"}).json()
    cabin_id = cabin["household"]["id"]

    accepted = post(bob, f"/invites/{token}/accept").json()

    assert accepted["household"]["id"] == home
    assert [h["id"] for h in accepted["households"]] == [cabin_id, home]

    post(bob, "/auth/logout")
    bob.get("/api/v1/auth/csrf")
    assert post(bob, "/auth/login", BOB).json()["household"] is None

    selected = post(bob, f"/households/{cabin_id}/select")
    assert selected.json()["household"]["id"] == cabin_id
    assert bob.get("/api/v1/auth/me").json() == selected.json()


def test_accepting_twice_over_conflicts(client: Client) -> None:
    home = signed_up(client)

    response = post(client, f"/invites/{invite_from(client, home)}/accept")

    assert response.status_code == 409


@pytest.mark.parametrize("action", ["signup", "accept"])
def test_an_unknown_invite_is_not_found(client: Client, action: str) -> None:
    if action == "accept":
        signed_up(client)

    assert client.get("/api/v1/invites/nope").status_code == 404
    assert post(client, f"/invites/nope/{action}", BOB).status_code == 404


def test_invite_sign_up_rejects_a_weak_password(client: Client) -> None:
    token = invite_from(client, signed_up(client))
    body = BOB | {"password": "123"}

    assert post(visitor(), f"/invites/{token}/signup", body).status_code == 422


def test_a_member_cannot_create_invites(client: Client) -> None:
    home = signed_up(client)
    bob = visitor()
    post(bob, f"/invites/{invite_from(client, home)}/signup", BOB)

    assert post(bob, f"/households/{home}/invites").status_code == 403


@pytest.mark.parametrize("action", ["invites", "select"])
def test_another_households_actions_are_not_found(
    member_client: MemberClient, action: str
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    _, other = member_client("bob@example.com", "Other")

    response = client.post(f"/api/v1/households/{other.id}/{action}")

    assert response.status_code == 404


@pytest.mark.parametrize(
    "path", ["/invites/x/signup", "/invites/x/accept", "/households/1/invites"]
)
def test_invite_posts_without_a_csrf_token_are_refused(
    member_client: MemberClient, path: str
) -> None:
    client = Client(enforce_csrf_checks=True)
    if path != "/invites/x/signup":
        client, _ = member_client("ana@example.com", "Home")
        client.handler.enforce_csrf_checks = True

    assert post(client, path, BOB).status_code == 403


def test_signing_up_through_an_invite_keeps_the_language(client: Client) -> None:
    token = invite_from(client, signed_up(client))

    response = post(visitor(), f"/invites/{token}/signup", BOB | {"language": "es-AR"})

    assert response.json()["language"] == "es-AR"
