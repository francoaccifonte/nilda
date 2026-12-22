import pytest
from django.test import Client
from django.utils import timezone

from apps.accounts.models import Invite
from apps.accounts.public.testing import MemberClient
from apps.accounts.tests.http_client import BOB, invite_from, post, signed_up, visitor

pytestmark = pytest.mark.django_db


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
        "time_zone": "America/Argentina/Buenos_Aires",
    }
    assert bob.get("/api/v1/auth/me").json() == response.json()
    assert bob.get(f"/api/v1/invites/{token}").status_code == 404
    assert post(visitor(), f"/invites/{token}/signup", BOB).status_code == 409


def test_signing_up_through_an_expired_invite_is_not_found(client: Client) -> None:
    token = invite_from(client, signed_up(client))
    Invite.objects.update(expires_at=timezone.now())

    response = post(visitor(), f"/invites/{token}/signup", BOB)

    assert response.status_code == 404
    assert response.json() == {"detail": "This invite link is invalid or has expired"}


def test_invite_sign_up_rejects_a_weak_password(client: Client) -> None:
    token = invite_from(client, signed_up(client))
    body = BOB | {"password": "123"}

    assert post(visitor(), f"/invites/{token}/signup", body).status_code == 422


def test_invite_sign_up_without_a_csrf_token_is_refused() -> None:
    client = Client(enforce_csrf_checks=True)

    assert post(client, "/invites/x/signup", BOB).status_code == 403


def test_signing_up_through_an_invite_keeps_the_language(client: Client) -> None:
    token = invite_from(client, signed_up(client))

    response = post(visitor(), f"/invites/{token}/signup", BOB | {"language": "es-AR"})

    assert response.json()["language"] == "es-AR"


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


@pytest.mark.parametrize("path", ["/invites/x/accept", "/households/1/invites"])
def test_invite_posts_without_a_csrf_token_are_refused(
    member_client: MemberClient, path: str
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    client.handler.enforce_csrf_checks = True

    assert post(client, path, BOB).status_code == 403


def test_an_invite_shows_its_household_and_expiry(client: Client) -> None:
    token = invite_from(client, signed_up(client))

    response = visitor().get(f"/api/v1/invites/{token}")

    assert response.status_code == 200
    assert response.json()["household_name"] == "Home"
    assert response.json()["expires_at"]


@pytest.mark.parametrize("field", ["expires_at", "used_at"])
def test_an_unusable_invite_is_not_found(client: Client, field: str) -> None:
    token = invite_from(client, signed_up(client))
    Invite.objects.update(**{field: timezone.now()})

    detail = client.get(f"/api/v1/invites/{token}")
    accepted = post(client, f"/invites/{token}/accept")

    assert detail.status_code == accepted.status_code == 404
    assert detail.json() == accepted.json()
    assert detail.json() == {"detail": "This invite link is invalid or has expired"}


def test_an_invite_token_with_a_nul_is_not_found(client: Client) -> None:
    signed_up(client)

    detail = client.get("/api/v1/invites/%00")
    accepted = post(client, "/invites/%00/accept")

    assert detail.status_code == accepted.status_code == 404
    assert detail.json() == accepted.json()
    assert detail.json() == {"detail": "This invite link is invalid or has expired"}


def test_accepting_as_a_member_explains_and_keeps_the_invite(client: Client) -> None:
    token = invite_from(client, signed_up(client))

    response = post(client, f"/invites/{token}/accept")

    assert response.status_code == 409
    assert response.json() == {"detail": "You are already a member of this household"}
    assert client.get(f"/api/v1/invites/{token}").status_code == 200
