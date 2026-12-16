import pytest
from django.test import Client
from django.utils import timezone

from apps.accounts.models import Invite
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
