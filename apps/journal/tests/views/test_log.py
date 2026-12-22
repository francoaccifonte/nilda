from typing import Any

import pytest
from django.test import Client

from apps.accounts.models import Membership, User
from apps.accounts.public.testing import MemberClient
from apps.catalog.models import Food, Portion

pytestmark = pytest.mark.django_db

DAY = "/api/v1/log/2026-12-21"

# Per 100 g, from USDA SR Legacy.
FOODS = {
    "Arroz blanco, cocido": (130, 2.69, 28.17, 0.28),
    "Pechuga de pollo, cocida": (165, 31.02, 0, 3.57),
    "Banana": (89, 1.09, 22.84, 0.33),
    "Manzana": (52, 0.26, 13.81, 0.17),
}


@pytest.fixture
def foods(db: None) -> dict[str, int]:
    ids = {}
    for usda_id, (name, (kcal, protein, carbs, fat)) in enumerate(FOODS.items(), 1):
        food = Food.objects.create(
            name=name,
            source="usda",
            usda_id=usda_id,
            kcal=kcal,
            protein_g=protein,
            carbs_g=carbs,
            fat_g=fat,
        )
        ids[name] = food.id
    return ids


def add(client: Client, food_id: int, grams: float, meal: str, **more: Any) -> Any:
    return post(client, {"food_id": food_id, "amount": grams, "meal_type": meal} | more)


def post(client: Client, body: dict[str, Any]) -> Any:
    return client.post(f"{DAY}/items", body, content_type="application/json")


def patch(client: Client, item_id: int, body: dict[str, Any]) -> Any:
    path = f"/api/v1/log/items/{item_id}"
    return client.patch(path, body, content_type="application/json")


def totals(kcal: float, protein: float, carbs: float, fat: float) -> dict[str, Any]:
    values = {"kcal": kcal, "protein_g": protein, "carbs_g": carbs, "fat_g": fat}
    return {k: pytest.approx(v) for k, v in values.items()} | {"incomplete": False}


def test_a_day_totals_lunch_and_snacks_from_the_foods_nutrients(
    member_client: MemberClient, foods: dict[str, int]
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    add(client, foods["Arroz blanco, cocido"], 200, "lunch")
    add(client, foods["Pechuga de pollo, cocida"], 150, "lunch")
    add(client, foods["Banana"], 120, "snack", ate_at="17:00")
    response = add(client, foods["Manzana"], 150, "snack", ate_at="10:30")

    assert response.status_code == 200
    day = response.json()
    assert day == client.get(DAY).json()
    assert day["date"] == "2026-12-21"
    breakfast, lunch, dinner, snack = day["meals"]
    assert [m["meal_type"] for m in day["meals"]] == [
        "breakfast",
        "lunch",
        "dinner",
        "snack",
    ]
    assert breakfast["lines"] == dinner["lines"] == []
    assert lunch["lines"][0]["totals"] == totals(260, 5.38, 56.34, 0.56)
    assert lunch["totals"] == totals(507.5, 51.91, 56.34, 5.915)
    assert [line["food_name"] for line in snack["lines"]] == ["Manzana", "Banana"]
    assert snack["lines"][0]["ate_at"] == "10:30:00"
    assert snack["totals"] == totals(184.8, 1.698, 48.123, 0.651)
    assert day["totals"] == totals(692.3, 53.608, 104.463, 6.566)


def test_two_large_eggs_at_breakfast_total_their_usda_weight(
    member_client: MemberClient, foods: dict[str, int]
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    # USDA SR Legacy 171287, "Egg, whole, raw, fresh": per 100 g, and 1 large = 50 g.
    huevo = Food.objects.create(
        name="Huevo",
        source="usda",
        usda_id=171287,
        kcal=143,
        protein_g=12.56,
        carbs_g=0.72,
        fat_g=9.51,
    )
    large = Portion.objects.create(food=huevo, description="1 large", grams=50)
    add(client, foods["Banana"], 0.12, "breakfast", unit="kg")

    day = add(
        client, huevo.id, 2, "breakfast", unit="portion", portion_id=large.id
    ).json()

    banana, eggs = day["meals"][0]["lines"]
    assert (banana["amount"], banana["unit"], banana["grams"]) == (0.12, "kg", 120)
    assert banana["portion"] is None
    assert (eggs["amount"], eggs["unit"], eggs["grams"]) == (2, "portion", 100)
    assert eggs["portion"] == {"id": large.id, "description": "1 large"}
    assert eggs["totals"] == totals(143, 12.56, 0.72, 9.51)
    # Banana: 120 g of 89 kcal, 1.09 g protein, 22.84 g carbs, 0.33 g fat per 100 g.
    assert day["meals"][0]["totals"] == totals(249.8, 13.868, 28.128, 9.906)
    assert day["totals"] == day["meals"][0]["totals"]


def test_a_portion_of_another_food_is_rejected(
    member_client: MemberClient, foods: dict[str, int]
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    cup = Portion.objects.create(
        food_id=foods["Arroz blanco, cocido"], description="1 cup", grams=158
    )
    item = add(client, foods["Banana"], 100, "snack").json()["meals"][3]["lines"][0]
    portion = {"unit": "portion", "portion_id": cup.id}

    for response in (
        add(client, foods["Banana"], 1, "snack", **portion),
        patch(client, item["id"], portion),
    ):
        assert response.status_code == 422
        assert response.json()["detail"] == "Unknown portion"


def test_an_unknown_nutrient_makes_line_meal_and_day_incomplete(
    member_client: MemberClient, foods: dict[str, int]
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    agua = Food.objects.create(name="Agua saborizada", source="usda", usda_id=99)
    add(client, foods["Manzana"], 100, "snack")
    day = add(client, agua.id, 500, "snack").json()

    line = day["meals"][3]["lines"][1]["totals"]
    assert line == {
        "kcal": None,
        "protein_g": None,
        "carbs_g": None,
        "fat_g": None,
        "incomplete": True,
    }
    assert day["meals"][3]["totals"]["incomplete"] is True
    assert day["meals"][3]["totals"]["kcal"] == 52
    assert day["totals"]["incomplete"] is True
    assert day["meals"][1]["totals"]["incomplete"] is False


def test_a_line_is_edited_and_deleted(
    member_client: MemberClient, foods: dict[str, int]
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    line = add(client, foods["Banana"], 100, "snack").json()["meals"][3]["lines"][0]

    day = patch(
        client,
        line["id"],
        {"food_id": foods["Manzana"], "amount": 200, "ate_at": "09:15"},
    ).json()
    [edited] = day["meals"][3]["lines"]
    assert (edited["food_name"], edited["amount"]) == ("Manzana", 200)
    assert edited["ate_at"] == "09:15:00"
    assert day["totals"]["kcal"] == 104

    moved = patch(client, line["id"], {"meal_type": "dinner", "ate_at": None}).json()
    assert moved["meals"][2]["lines"][0]["ate_at"] is None

    response = client.delete(f"/api/v1/log/items/{line['id']}")
    assert response.status_code == 200
    assert response.json()["meals"][2]["lines"] == []


@pytest.mark.parametrize(
    ("change", "detail"),
    [
        ({"amount": 0}, "Amount must be more than 0"),
        ({"food_id": 0}, "Unknown food"),
        ({"meal_type": "brunch"}, "meal_type: Input should be"),
    ],
)
def test_an_invalid_line_is_rejected(
    member_client: MemberClient, foods: dict[str, int], change: Any, detail: str
) -> None:
    client, _ = member_client("ana@example.com", "Home")
    item = add(client, foods["Banana"], 100, "snack").json()["meals"][3]["lines"][0]

    for response in (
        post(
            client,
            {"food_id": item["food_id"], "amount": 100, "meal_type": "snack"} | change,
        ),
        patch(client, item["id"], change),
    ):
        assert response.status_code == 422
        assert response.json()["detail"].startswith(detail)


def test_lines_are_private_to_their_user(
    member_client: MemberClient, foods: dict[str, int]
) -> None:
    client, home = member_client("ana@example.com", "Home")
    stranger, _ = member_client("eve@example.com", "Other")
    bob = User.objects.create_user("bob@example.com")
    Membership.objects.create(user=bob, household_id=home.id, role="member")
    housemate = Client()
    housemate.force_login(bob)
    item = add(client, foods["Banana"], 100, "snack").json()["meals"][3]["lines"][0]

    for other in (housemate, stranger):
        assert other.get(DAY).json()["meals"][3]["lines"] == []
        assert patch(other, item["id"], {"amount": 5}).status_code == 404
        assert other.delete(f"/api/v1/log/items/{item['id']}").status_code == 404
    assert client.get(DAY).json()["meals"][3]["lines"][0]["amount"] == 100


def test_an_invalid_date_is_rejected(member_client: MemberClient) -> None:
    client, _ = member_client("ana@example.com", "Home")

    assert client.get("/api/v1/log/2026-02-30").status_code == 422


def test_requires_a_session_and_a_csrf_token(member_client: MemberClient) -> None:
    assert Client().get(DAY).status_code == 401
    client, _ = member_client("ana@example.com", "Home")
    strict = Client(enforce_csrf_checks=True)
    strict.cookies = client.cookies

    assert strict.delete("/api/v1/log/items/1").status_code == 403
