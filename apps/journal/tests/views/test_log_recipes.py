import pytest
from django.test import Client

from apps.accounts.public.testing import MemberClient
from apps.journal.tests.views.conftest import DAY, patch, post

pytestmark = pytest.mark.django_db


def recipe(client: Client, food_id: int, servings: float) -> int:
    """A recipe of 400 g of the food."""
    body = {
        "name": "Tarta de arroz",
        "servings": servings,
        "ingredients": [{"food_id": food_id, "amount": 400}],
    }
    response = client.post("/api/v1/recipes", body, content_type="application/json")
    return int(response.json()["id"])


def test_one_serving_of_a_4_serving_recipe_adds_a_quarter_of_it(
    member_client: MemberClient, foods: dict[str, int]
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    tarta = recipe(client, foods["Arroz blanco, cocido"], servings=4)

    response = post(client, {"recipe_id": tarta, "amount": 1, "meal_type": "lunch"})

    assert response.status_code == 200
    [line] = response.json()["meals"][1]["lines"]
    assert line == {
        "id": line["id"],
        "meal_type": "lunch",
        "ate_at": None,
        "food_id": None,
        "food_name": None,
        "recipe_id": tarta,
        "recipe_name": "Tarta de arroz",
        "amount": 1,
        "unit": "serving",
        "portion": None,
        "grams": None,
        # A quarter of 400 g of rice.
        "totals": {
            "kcal": pytest.approx(130),
            "protein_g": pytest.approx(2.69),
            "carbs_g": pytest.approx(28.17),
            "fat_g": pytest.approx(0.28),
            "incomplete": False,
        },
    }


def test_an_incomplete_recipe_makes_the_day_incomplete(
    member_client: MemberClient, foods: dict[str, int]
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    empty = client.post(
        "/api/v1/recipes",
        {"name": "Guiso", "servings": 2},
        content_type="application/json",
    ).json()["id"]

    day = post(client, {"recipe_id": empty, "amount": 1, "meal_type": "dinner"})

    assert day.json()["totals"]["incomplete"] is True


def test_deleting_a_logged_recipe_keeps_the_line_and_its_totals(
    member_client: MemberClient, foods: dict[str, int]
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    tarta = recipe(client, foods["Banana"], servings=2)
    before = post(client, {"recipe_id": tarta, "amount": 0.5, "meal_type": "snack"})

    client.delete(f"/api/v1/recipes/{tarta}")

    assert client.get(DAY).json() == before.json()


def test_a_line_switches_from_a_food_to_a_recipe(
    member_client: MemberClient, foods: dict[str, int]
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    tarta = recipe(client, foods["Manzana"], servings=4)
    day = post(
        client, {"food_id": foods["Manzana"], "amount": 100, "meal_type": "snack"}
    )
    [line] = day.json()["meals"][3]["lines"]

    response = patch(client, line["id"], {"recipe_id": tarta})

    [changed] = response.json()["meals"][3]["lines"]
    assert (changed["recipe_id"], changed["food_id"], changed["unit"]) == (
        tarta,
        None,
        "serving",
    )


def test_another_households_recipe_is_unknown(
    member_client: MemberClient, foods: dict[str, int]
) -> None:
    ana, _ = member_client("ana@example.com", "Home")
    beto, _ = member_client("beto@example.com", "Other")
    theirs = recipe(beto, foods["Banana"], servings=1)

    response = post(ana, {"recipe_id": theirs, "amount": 1, "meal_type": "lunch"})

    assert response.status_code == 422
    assert response.json() == {"detail": "Unknown recipe"}
