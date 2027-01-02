from datetime import UTC, datetime
from typing import Any

import pytest
from django.test import Client
from django.utils import timezone

from apps.accounts.public.testing import MemberClient
from apps.catalog.models import Food, Portion

pytestmark = pytest.mark.django_db

PATH = "/api/v1/planned-meals"
FRIDAY = f"{PATH}/2026-12-25/dinner"


def put(client: Client, path: str, body: dict[str, Any]) -> Any:
    return client.put(path, body, content_type="application/json")


def test_a_food_meal_reads_back_in_its_range(
    member_client: MemberClient, pizza: Food, slice_: Portion
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    body = {"food_id": pizza.id, "amount": 300, "unit": "g", "note": "Ana's birthday"}

    saved = put(client, FRIDAY, body)

    assert saved.status_code == 200
    meal = {
        "date": "2026-12-25",
        "meal_type": "dinner",
        "people": 1,
        "recipe": None,
        "food": {"id": pizza.id, "name": "Pizza"},
        "amount": 300,
        "unit": "g",
        "portion": None,
        "grams": 300,
        "note": "Ana's birthday",
        "leftover_of": None,
        "cooked_servings": None,
    }
    assert saved.json() == meal
    read = client.get(PATH, {"from": "2026-12-25", "to": "2026-12-25"})
    day = {
        "date": "2026-12-25",
        "kcal": None,
        "protein_g": None,
        "carbs_g": None,
        "fat_g": None,
        "incomplete": True,
    }
    assert read.json() == {"meals": [meal], "days": [day]}


def test_a_recipe_meal_names_the_recipe_and_people_can_change(
    member_client: MemberClient,
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    recipe = client.post(
        "/api/v1/recipes",
        {"name": "Tarta", "servings": 4},
        content_type="application/json",
    ).json()

    meal = put(client, FRIDAY, {"recipe_id": recipe["id"], "people": 3}).json()
    note = put(client, FRIDAY, {"note": "Out"}).json()

    assert meal["recipe"] == {"id": recipe["id"], "name": "Tarta", "deleted": False}
    assert (note["recipe"], note["note"], note["people"]) == (None, "Out", 3)


def test_a_food_by_the_portion(
    member_client: MemberClient, pizza: Food, slice_: Portion
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    body = {
        "food_id": pizza.id,
        "amount": 2,
        "unit": "portion",
        "portion_id": slice_.id,
    }

    meal = put(client, FRIDAY, body).json()

    assert meal["portion"] == {"id": slice_.id, "name": "1 slice"}
    assert meal["grams"] == 200


@pytest.mark.parametrize(
    ("path", "body", "detail"),
    [
        (FRIDAY, {"note": ""}, "A meal needs a recipe, a food or a note"),
        (FRIDAY, {"recipe_id": 0}, "Unknown recipe"),
        (FRIDAY, {"note": "x", "people": 0}, "People must be at least 1"),
        (f"{PATH}/2026-12-25/brunch", {"note": "x"}, None),
        (f"{PATH}/2026-13-25/dinner", {"note": "x"}, None),
    ],
)
def test_put_rejects_unplannable_meals(
    member_client: MemberClient, path: str, body: dict[str, Any], detail: str | None
) -> None:
    client, _ = member_client("ana@example.com", "Home")

    response = put(client, path, body)

    assert response.status_code == 422
    if detail:
        assert response.json() == {"detail": detail}


def test_read_rejects_to_before_from(member_client: MemberClient) -> None:
    client, _ = member_client("ana@example.com", "Home")

    response = client.get(PATH, {"from": "2026-12-25", "to": "2026-12-24"})

    assert response.status_code == 422
    assert response.json() == {"detail": "to must be on or after from"}


def test_delete_empties_the_slot_once(member_client: MemberClient) -> None:
    client, _ = member_client("ana@example.com", "Home")
    put(client, FRIDAY, {"note": "Asado"})

    assert client.delete(FRIDAY).status_code == 204
    assert client.delete(FRIDAY).status_code == 404
    read = client.get(PATH, {"from": "2026-12-25", "to": "2026-12-25"})
    assert read.json()["meals"] == []


def test_other_households_meals_are_invisible(member_client: MemberClient) -> None:
    ana, _ = member_client("ana@example.com", "Home")
    bob, _ = member_client("bob@example.com", "Other")
    put(bob, FRIDAY, {"note": "Bob's"})

    read = ana.get(PATH, {"from": "2026-12-25", "to": "2026-12-25"})
    assert read.json()["meals"] == []
    assert ana.delete(FRIDAY).status_code == 404
    assert put(ana, FRIDAY, {"note": "Ana's"}).status_code == 200
    [theirs] = bob.get(PATH, {"from": "2026-12-25", "to": "2026-12-25"}).json()["meals"]
    assert theirs["note"] == "Bob's"


def test_current_window_from_last_sunday(
    member_client: MemberClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Wednesday 2026-12-23 in Buenos Aires.
    now = datetime(2026, 12, 23, 15, tzinfo=UTC)
    monkeypatch.setattr(timezone, "now", lambda: now)
    client, _ = member_client("ana@example.com", "Home")
    put(client, f"{PATH}/2026-12-20/lunch", {"note": "Asado"})

    response = client.get(f"{PATH}/current-window")

    assert response.json() == {
        "from": "2026-12-20",
        "to": "2026-12-26",
        "meal_types": ["lunch", "dinner"],
        "empty": 13,
    }


def test_needs_a_login() -> None:
    assert Client().get(f"{PATH}/current-window").status_code == 401
