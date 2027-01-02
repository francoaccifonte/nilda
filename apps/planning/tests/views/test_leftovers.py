from typing import Any

import pytest
from django.test import Client

from apps.accounts.public.testing import MemberClient

pytestmark = pytest.mark.django_db

PATH = "/api/v1/planned-meals"


def put(client: Client, path: str, body: dict[str, Any]) -> Any:
    return client.put(path, body, content_type="application/json")


def recipe_id(client: Client) -> int:
    recipe = client.post(
        "/api/v1/recipes",
        {"name": "Tarta", "servings": 4},
        content_type="application/json",
    )
    return int(recipe.json()["id"])


MONDAY = f"{PATH}/2026-12-21/dinner"
TUESDAY_LUNCH = {"date": "2026-12-22", "meal_type": "lunch"}


def test_cook_extra_for_tuesdays_lunch_until_monday_is_deleted(
    member_client: MemberClient,
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    put(client, MONDAY, {"recipe_id": recipe_id(client), "people": 2})

    saved = put(client, f"{MONDAY}/leftovers", {"targets": [TUESDAY_LUNCH]})

    assert saved.status_code == 200
    monday, tuesday = saved.json()
    assert monday["cooked_servings"] == 4
    assert tuesday["leftover_of"] == {"date": "2026-12-21", "meal_type": "dinner"}
    assert (tuesday["recipe"]["name"], tuesday["people"]) == ("Tarta", 2)
    assert client.delete(MONDAY).status_code == 204
    read = client.get(PATH, {"from": "2026-12-21", "to": "2026-12-22"}).json()
    assert read["meals"] == []
    assert [d["date"] for d in read["days"]] == ["2026-12-21", "2026-12-22"]


@pytest.mark.parametrize(
    ("target", "detail"),
    [
        (
            {"date": "2026-12-21", "meal_type": "lunch"},
            "Leftovers must be in later slots",
        ),
        (TUESDAY_LUNCH, "The slot already has a meal"),
    ],
)
def test_leftovers_reject_earlier_or_planned_slots(
    member_client: MemberClient, target: dict[str, str], detail: str
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    put(client, MONDAY, {"recipe_id": recipe_id(client)})
    put(client, f"{PATH}/2026-12-22/lunch", {"note": "Out"})

    response = put(client, f"{MONDAY}/leftovers", {"targets": [target]})

    assert response.status_code == 422
    assert response.json() == {"detail": detail}


def test_another_households_meal_has_no_leftovers(member_client: MemberClient) -> None:
    ana, _ = member_client("ana@example.com", "Home")
    bob, _ = member_client("bob@example.com", "Other")
    put(bob, MONDAY, {"recipe_id": recipe_id(bob)})

    response = put(ana, f"{MONDAY}/leftovers", {"targets": [TUESDAY_LUNCH]})

    assert response.status_code == 404
