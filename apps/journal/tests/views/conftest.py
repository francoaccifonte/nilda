from typing import Any

import pytest
from django.test import Client

from apps.catalog.models import Food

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
