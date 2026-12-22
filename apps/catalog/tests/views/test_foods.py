from typing import Any

import pytest
from django.test import Client

from apps.accounts.public.testing import AssertIsolated, MemberClient
from apps.catalog.models import Portion
from apps.catalog.tests.conftest import MakeFood

pytestmark = pytest.mark.django_db


def test_search_returns_matching_foods(
    member_client: MemberClient, curated_food: MakeFood
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    pechuga = curated_food("Pechuga de pollo, cruda")
    curated_food("Tomate")

    response = client.get("/api/v1/foods", {"q": "pechuga"})

    assert response.status_code == 200
    assert response.json() == [{"id": pechuga.id, "name": "Pechuga de pollo, cruda"}]


def test_search_without_a_query_returns_nothing(
    member_client: MemberClient, curated_food: MakeFood
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    curated_food("Tomate")

    assert client.get("/api/v1/foods").json() == []


def test_detail_returns_nutrients_per_100_g(
    member_client: MemberClient, curated_food: MakeFood
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    tomate = curated_food("Tomate", kcal=18, protein_g=0.88, sodium_mg=5)

    response = client.get(f"/api/v1/foods/{tomate.id}")

    assert response.status_code == 200
    assert response.json() == {
        "id": tomate.id,
        "name": "Tomate",
        "source": "usda",
        "kcal": 18,
        "protein_g": 0.88,
        "carbs_g": None,
        "fat_g": None,
        "fiber_g": None,
        "sugar_g": None,
        "sat_fat_g": None,
        "sodium_mg": 5,
        "portions": [],
    }


def test_detail_lists_the_foods_portions(
    member_client: MemberClient, curated_food: MakeFood
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    huevo = curated_food("Huevo")
    large = Portion.objects.create(food=huevo, description="1 large", grams=50)

    portions = client.get(f"/api/v1/foods/{huevo.id}").json()["portions"]

    assert portions == [{"id": large.id, "description": "1 large", "grams": 50}]


def test_detail_of_a_missing_food_is_not_found(member_client: MemberClient) -> None:
    client, _ = member_client("ana@example.com", "Home")

    response = client.get("/api/v1/foods/0")

    assert response.status_code == 404
    assert response.json() == {"detail": "Not Found"}


LABEL = {"name": "Alfajor", "grams": 30, "kcal": 120, "fat_g": 6}


def create(client: Client, body: dict[str, Any]) -> Any:
    return client.post("/api/v1/foods", body, content_type="application/json")


def update(client: Client, food_id: int, body: dict[str, Any]) -> Any:
    return client.patch(
        f"/api/v1/foods/{food_id}", body, content_type="application/json"
    )


def test_a_label_is_saved_per_100_g(member_client: MemberClient) -> None:
    client, _ = member_client("ana@example.com", "Home")

    response = create(client, LABEL)

    assert response.status_code == 201
    food = response.json()
    assert (food["name"], food["source"], food["kcal"], food["fat_g"]) == (
        "Alfajor",
        "custom",
        400,
        20,
    )
    assert food["protein_g"] is None
    assert client.get("/api/v1/foods", {"q": "alfajor"}).json() == [
        {"id": food["id"], "name": "Alfajor"}
    ]


def test_grams_default_to_100(member_client: MemberClient) -> None:
    client, _ = member_client("ana@example.com", "Home")

    assert create(client, {"name": "Alfajor", "kcal": 400}).json()["kcal"] == 400


def test_an_invalid_label_is_rejected(member_client: MemberClient) -> None:
    client, _ = member_client("ana@example.com", "Home")

    response = create(client, LABEL | {"grams": 0})

    assert response.status_code == 422
    assert response.json() == {"detail": "Grams must be more than 0"}


@pytest.mark.parametrize(
    ("change", "detail"),
    [
        ({"name": "a" * 201}, "Name can't be longer than 200 characters"),
        ({"kcal": float("nan")}, "Nutrients must be finite numbers"),
        ({"grams": float("inf")}, "Grams must be a finite number"),
    ],
)
def test_an_unstorable_label_is_rejected(
    member_client: MemberClient, change: dict[str, Any], detail: str
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    food_id = create(client, LABEL).json()["id"]

    for response in (
        create(client, LABEL | change),
        update(client, food_id, LABEL | change),
    ):
        assert response.status_code == 422
        assert response.json() == {"detail": detail}


def test_a_member_edits_a_custom_food(member_client: MemberClient) -> None:
    client, _ = member_client("ana@example.com", "Home")
    food_id = create(client, LABEL).json()["id"]

    response = update(client, food_id, {"name": "Alfajor triple", "kcal": 450})

    assert response.status_code == 200
    assert (response.json()["name"], response.json()["kcal"]) == ("Alfajor triple", 450)
    assert response.json()["fat_g"] is None


def test_a_curated_food_is_read_only(
    member_client: MemberClient, curated_food: MakeFood
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    tomate = curated_food("Tomate")

    response = update(client, tomate.id, LABEL)

    assert response.status_code == 403
    assert response.json() == {"detail": "Curated foods can't be edited"}


def test_another_households_custom_food_is_isolated(
    member_client: MemberClient, assert_isolated: AssertIsolated
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    other_client, _ = member_client("bob@example.com", "Other")
    own_id = create(client, LABEL).json()["id"]
    other_id = create(other_client, LABEL | {"name": "Alfajor de Bob"}).json()["id"]

    assert_isolated(client, "/api/v1/foods/{id}", own_id, other_id)
    assert client.get("/api/v1/foods", {"q": "bob"}).json() == []
    assert update(client, other_id, LABEL).status_code == 404
    assert other_client.get(f"/api/v1/foods/{other_id}").json()["name"] == (
        "Alfajor de Bob"
    )


@pytest.mark.parametrize("path", ["/api/v1/foods?q=tomate", "/api/v1/foods/1"])
def test_requires_a_session(path: str) -> None:
    assert Client().get(path).status_code == 401


def test_saving_requires_a_session() -> None:
    assert create(Client(), LABEL).status_code == 401
    assert update(Client(), 1, LABEL).status_code == 401


def test_saving_requires_a_csrf_token(member_client: MemberClient) -> None:
    client, _ = member_client("ana@example.com", "Home")
    strict = Client(enforce_csrf_checks=True)
    strict.cookies = client.cookies

    assert create(strict, LABEL).status_code == 403
