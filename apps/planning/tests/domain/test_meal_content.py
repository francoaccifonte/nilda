import pytest

from apps.catalog.public.units import Unit
from apps.planning.domain.meal_content import MealContent, content_errors, people_error


@pytest.mark.parametrize(
    "content",
    [
        MealContent(recipe_id=1),
        MealContent(food_id=1, amount=300, unit=Unit.G, note="Ana's birthday"),
        MealContent(food_id=1, amount=2, unit=Unit.PORTION, portion_id=3),
        MealContent(note="Out"),
    ],
)
def test_a_recipe_a_food_or_a_note_is_a_meal(content: MealContent) -> None:
    assert content_errors(content) == []


@pytest.mark.parametrize(
    ("content", "error"),
    [
        (MealContent(), "A meal needs a recipe, a food or a note"),
        (MealContent(note="  "), "A meal needs a recipe, a food or a note"),
        (
            MealContent(recipe_id=1, food_id=2, amount=1, unit=Unit.G),
            "A meal has a recipe or a food, not both",
        ),
        (
            MealContent(recipe_id=1, amount=1),
            "Amount, unit and portion are only for foods",
        ),
        (
            MealContent(note="x", unit=Unit.G),
            "Amount, unit and portion are only for foods",
        ),
        (MealContent(food_id=1, unit=Unit.G), "A food needs an amount and a unit"),
        (MealContent(food_id=1, amount=1), "A food needs an amount and a unit"),
        (
            MealContent(food_id=1, amount=float("inf"), unit=Unit.G),
            "Amount must be a finite number",
        ),
        (
            MealContent(food_id=1, amount=float("nan"), unit=Unit.G),
            "Amount must be a finite number",
        ),
        (MealContent(food_id=1, amount=0, unit=Unit.G), "Amount must be more than 0"),
        (
            MealContent(food_id=1, amount=1, unit=Unit.PORTION),
            "Portion is required for the portion unit",
        ),
        (
            MealContent(food_id=1, amount=1, unit=Unit.KG, portion_id=3),
            "Portion is only allowed with the portion unit",
        ),
    ],
)
def test_rejects_meals_that_cant_be_stored(content: MealContent, error: str) -> None:
    assert content_errors(content) == [error]


def test_people_must_be_at_least_one() -> None:
    assert people_error(1) is None
    assert people_error(0) == "People must be at least 1"
