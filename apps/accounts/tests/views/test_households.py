import pytest
from django.test import Client

from apps.accounts.public.testing import AssertIsolated, MemberClient
from apps.accounts.tests.http_client import (
    BOB,
    invite_from,
    post,
    signed_up,
    visitor,
)

pytestmark = pytest.mark.django_db


def test_another_households_url_is_not_found(
    member_client: MemberClient, assert_isolated: AssertIsolated
) -> None:
    client, own = member_client("ana@example.com", "Home")
    _, other = member_client("bob@example.com", "Other")

    assert_isolated(client, "/api/v1/households/{id}", own.id, other.id)
    response = client.get(f"/api/v1/households/{other.id}")
    assert response.json() == {"detail": "Not Found"}


def test_a_member_cannot_create_invites(client: Client) -> None:
    home = signed_up(client)
    bob = visitor()
    post(bob, f"/invites/{invite_from(client, home)}/signup", BOB)

    response = post(bob, f"/households/{home}/invites")

    assert response.status_code == 403
    assert response.json() == {"detail": "Only the owner can invite"}


@pytest.mark.parametrize("action", ["invites", "select"])
def test_another_households_actions_are_not_found(
    member_client: MemberClient, action: str
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    _, other = member_client("bob@example.com", "Other")

    response = client.post(f"/api/v1/households/{other.id}/{action}")

    assert response.status_code == 404
    assert response.json() == {"detail": "Not Found"}


def test_the_detail_carries_the_default_time_zone(client: Client) -> None:
    home = signed_up(client)

    detail = client.get(f"/api/v1/households/{home}").json()

    assert detail["time_zone"] == "America/Argentina/Buenos_Aires"
