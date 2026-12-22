from typing import Any

import pytest
from django.test import Client

from apps.accounts.public.testing import AssertIsolated, MemberClient
from apps.catalog.models import Portion
from apps.catalog.tests.conftest import MakeFood

pytestmark = pytest.mark.django_db


def create(client: Client, body: dict[str, Any]) -> Any:
    return client.post("/api/v1/recipes", body, content_type="application/json")


def tarta(huevo_id: int, portion_id: int, papa_id: int) -> dict[str, Any]:
    return {
        "name": "Tarta de papa",
        "servings": 2,
        "notes": "Horno fuerte",
        "ingredients": [
            {"food_id": papa_id, "amount": 0.5, "unit": "kg"},
            {
                "food_id": huevo_id,
                "amount": 2,
                "unit": "portion",
                "portion_id": portion_id,
            },
        ],
    }


@pytest.fixture
def body(curated_food: MakeFood) -> dict[str, Any]:
    huevo = curated_food("Huevo", kcal=143, protein_g=12.6, carbs_g=0.7, fat_g=9.5)
    large = Portion.objects.create(food=huevo, description="1 large", grams=50)
    papa = curated_food("Papa", kcal=77, protein_g=2, carbs_g=17, fat_g=0.1)
    return tarta(huevo.id, large.id, papa.id)


def test_create_answers_the_recipe_with_its_nutrition(
    member_client: MemberClient, body: dict[str, Any]
) -> None:
    client, _ = member_client("ana@example.com", "Home")

    response = create(client, body)

    assert response.status_code == 201
    recipe = response.json()
    papa, huevo = recipe.pop("ingredients")
    assert papa == {
        "food_id": body["ingredients"][0]["food_id"],
        "food_name": "Papa",
        "amount": 0.5,
        "unit": "kg",
        "portion": None,
        "grams": 500,
    }
    assert (huevo["portion"]["description"], huevo["grams"]) == ("1 large", 100)
    # 500 g of papa and 100 g of huevo, over 2 servings.
    assert recipe == {
        "id": recipe["id"],
        "name": "Tarta de papa",
        "servings": 2,
        "notes": "Horno fuerte",
        "deleted": False,
        "incomplete": False,
        "total": {
            "kcal": pytest.approx(528),
            "protein_g": pytest.approx(22.6),
            "carbs_g": pytest.approx(85.7),
            "fat_g": pytest.approx(10),
        },
        "per_serving": {
            "kcal": pytest.approx(264),
            "protein_g": pytest.approx(11.3),
            "carbs_g": pytest.approx(42.85),
            "fat_g": pytest.approx(5),
        },
    }


def test_create_rejects_an_invalid_recipe(member_client: MemberClient) -> None:
    client, _ = member_client("ana@example.com", "Home")

    response = create(client, {"name": "Tarta", "servings": 0})

    assert response.status_code == 422
    assert response.json() == {"detail": "Servings must be more than 0"}


def test_a_recipe_without_ingredients_is_incomplete(
    member_client: MemberClient,
) -> None:
    client, _ = member_client("ana@example.com", "Home")

    recipe = create(client, {"name": "Tarta", "servings": 1}).json()

    assert (recipe["incomplete"], recipe["total"]["kcal"]) == (True, 0)


def test_search_lists_summaries_and_filters_incomplete(
    member_client: MemberClient, body: dict[str, Any]
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    full = create(client, body).json()
    empty = create(client, {"name": "Guiso", "servings": 4}).json()

    everything = client.get("/api/v1/recipes").json()
    incomplete = client.get("/api/v1/recipes", {"incomplete": "true"}).json()
    found = client.get("/api/v1/recipes", {"q": "papa"}).json()

    assert everything == [
        {"id": empty["id"], "name": "Guiso", "incomplete": True},
        {"id": full["id"], "name": "Tarta de papa", "incomplete": False},
    ]
    assert incomplete == [everything[0]]
    assert found == [everything[1]]


def test_update_replaces_the_recipe(
    member_client: MemberClient, body: dict[str, Any]
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    recipe_id = create(client, body).json()["id"]
    changed = body | {"servings": 4, "ingredients": body["ingredients"][:1]}

    response = client.patch(
        f"/api/v1/recipes/{recipe_id}", changed, content_type="application/json"
    )

    assert response.status_code == 200
    recipe = response.json()
    assert (recipe["servings"], len(recipe["ingredients"])) == (4, 1)
    assert recipe["per_serving"]["kcal"] == pytest.approx(96.25)


def test_update_rejects_a_portion_of_another_food(
    member_client: MemberClient, body: dict[str, Any]
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    recipe_id = create(client, body).json()["id"]
    huevo = body["ingredients"][1]
    wrong = body | {
        "ingredients": [huevo | {"food_id": body["ingredients"][0]["food_id"]}]
    }

    response = client.patch(
        f"/api/v1/recipes/{recipe_id}", wrong, content_type="application/json"
    )

    assert response.status_code == 422
    assert response.json() == {"detail": "Unknown portion"}


def test_delete_hides_the_recipe_but_keeps_it_readable(
    member_client: MemberClient, body: dict[str, Any]
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    recipe_id = create(client, body).json()["id"]

    response = client.delete(f"/api/v1/recipes/{recipe_id}")

    assert response.status_code == 204
    assert client.get("/api/v1/recipes").json() == []
    detail = client.get(f"/api/v1/recipes/{recipe_id}").json()
    assert (detail["name"], detail["deleted"]) == ("Tarta de papa", True)
    assert client.delete(f"/api/v1/recipes/{recipe_id}").status_code == 404


def test_recipes_are_isolated_between_households(
    member_client: MemberClient, assert_isolated: AssertIsolated
) -> None:
    ana, _ = member_client("ana@example.com", "Home")
    beto, _ = member_client("beto@example.com", "Other")
    own = create(ana, {"name": "Tarta", "servings": 1}).json()["id"]
    other = create(beto, {"name": "Guiso", "servings": 1}).json()["id"]

    assert_isolated(ana, "/api/v1/recipes/{id}", own, other)
    assert [r["name"] for r in ana.get("/api/v1/recipes").json()] == ["Tarta"]
    assert ana.delete(f"/api/v1/recipes/{other}").status_code == 404


def test_recipes_need_a_login() -> None:
    assert Client().get("/api/v1/recipes").status_code == 401
