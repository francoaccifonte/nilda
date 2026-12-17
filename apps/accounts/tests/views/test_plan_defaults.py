from typing import Any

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

PATH = "/households/{id}/plan-defaults"
STANDARD = {"start_weekday": 6, "length_days": 7, "meal_types": ["lunch", "dinner"]}
CHOSEN = {"start_weekday": 0, "length_days": 14, "meal_types": ["breakfast"]}


def read(client: Client, household_id: int) -> Any:
    return client.get("/api/v1" + PATH.format(id=household_id)).json()


def test_a_change_persists(client: Client) -> None:
    home = signed_up(client)
    assert read(client, home) == STANDARD

    response = patch(client, PATH.format(id=home), CHOSEN)

    assert response.status_code == 200
    assert response.json() == CHOSEN
    assert read(client, home) == CHOSEN


def test_any_member_can_change_them(client: Client) -> None:
    home = signed_up(client)
    bob = visitor()
    post(bob, f"/invites/{invite_from(client, home)}/signup", BOB)

    assert patch(bob, PATH.format(id=home), CHOSEN).status_code == 200
    assert read(client, home) == CHOSEN


@pytest.mark.parametrize(
    "change",
    [
        {"start_weekday": 7},
        {"length_days": 0},
        {"length_days": 32},
        {"meal_types": []},
        {"meal_types": ["brunch"]},
        {"length_days": None},
    ],
)
def test_invalid_values_are_rejected(client: Client, change: dict[str, Any]) -> None:
    home = signed_up(client)

    response = patch(client, PATH.format(id=home), CHOSEN | change)

    assert response.status_code == 422
    assert read(client, home) == STANDARD


def test_another_households_defaults_are_isolated(
    member_client: MemberClient, assert_isolated: AssertIsolated
) -> None:
    client, own = member_client("ana@example.com", "Home")
    other_client, other = member_client("bob@example.com", "Other")

    assert_isolated(client, "/api/v1" + PATH, own.id, other.id)
    response = patch(client, PATH.format(id=other.id), CHOSEN)

    assert response.status_code == 404
    assert response.json() == {"detail": "Not Found"}
    assert read(other_client, other.id) == STANDARD


def test_requires_a_session(client: Client) -> None:
    assert client.get("/api/v1" + PATH.format(id=1)).status_code == 401
    assert patch(client, PATH.format(id=1), CHOSEN).status_code == 401


def test_changing_requires_a_csrf_token(client: Client) -> None:
    home = signed_up(client)
    del client.cookies["csrftoken"]

    assert patch(client, PATH.format(id=home), CHOSEN).status_code == 403
