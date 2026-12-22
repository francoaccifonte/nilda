import pytest

from apps.accounts.public.testing import MemberClient
from apps.catalog.models import Food, Portion
from apps.journal.tests.views.conftest import add, patch, totals

pytestmark = pytest.mark.django_db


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
