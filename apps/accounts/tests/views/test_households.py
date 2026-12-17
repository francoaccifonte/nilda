import pytest
from django.test import Client

from apps.accounts.public.testing import AssertIsolated, MemberClient
from apps.accounts.tests.http_client import (
    BOB,
    invite_from,
    patch,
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


def test_any_member_can_update_the_household(client: Client) -> None:
    home = signed_up(client)
    bob = visitor()
    post(bob, f"/invites/{invite_from(client, home)}/signup", BOB)
    body = {"name": " Cabin ", "time_zone": "Europe/Madrid"}

    assert patch(bob, f"/households/{home}", body).status_code == 200

    detail = client.get(f"/api/v1/households/{home}").json()
    assert (detail["name"], detail["time_zone"]) == ("Cabin", "Europe/Madrid")


@pytest.mark.parametrize(
    "body",
    [
        {"name": "  "},
        {"name": "x" * 101},
        {"name": "a\x00b"},
        {"time_zone": "Mars/Olympus"},
    ],
)
def test_invalid_changes_are_rejected(client: Client, body: dict[str, str]) -> None:
    home = signed_up(client)

    assert patch(client, f"/households/{home}", body).status_code == 422

    detail = client.get(f"/api/v1/households/{home}").json()
    assert (detail["name"], detail["time_zone"]) == (
        "Home",
        "America/Argentina/Buenos_Aires",
    )


def test_another_household_cannot_be_updated(client: Client) -> None:
    signed_up(client)
    bob = visitor()
    other = post(bob, "/auth/signup", {**BOB, "household_name": "Other"}).json()
    other_id = other["household"]["id"]

    response = patch(client, f"/households/{other_id}", {"name": "Mine"})

    assert response.status_code == 404
    assert bob.get(f"/api/v1/households/{other_id}").json()["name"] == "Other"


def test_updating_requires_a_session_and_a_csrf_token(client: Client) -> None:
    assert patch(client, "/households/1", {"name": "Mine"}).status_code == 401
    home = signed_up(client)
    del client.cookies["csrftoken"]

    assert patch(client, f"/households/{home}", {"name": "Mine"}).status_code == 403
