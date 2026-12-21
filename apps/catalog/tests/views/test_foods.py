import pytest
from django.test import Client

from apps.accounts.public.testing import MemberClient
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
    }


def test_detail_of_a_missing_food_is_not_found(member_client: MemberClient) -> None:
    client, _ = member_client("ana@example.com", "Home")

    response = client.get("/api/v1/foods/0")

    assert response.status_code == 404
    assert response.json() == {"detail": "Not Found"}


@pytest.mark.parametrize("path", ["/api/v1/foods?q=tomate", "/api/v1/foods/1"])
def test_requires_a_session(path: str) -> None:
    assert Client().get(path).status_code == 401
