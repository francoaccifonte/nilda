import pytest

from apps.catalog.domain.recipe_nutrition import Macros, nutrition_of

PAPA = {"kcal": 77, "protein_g": 2, "carbs_g": 17, "fat_g": 0.1}
QUESO = {"kcal": 300, "protein_g": 22, "carbs_g": 2, "fat_g": None}


def test_sums_the_ingredients_and_divides_by_servings() -> None:
    nutrition = nutrition_of([(PAPA, 500), (PAPA, 100)], servings=2)

    assert nutrition.total == Macros(462, 12, 102, pytest.approx(0.6))
    assert nutrition.per_serving == Macros(231, 6, 51, pytest.approx(0.3))
    assert not nutrition.incomplete


def test_an_unknown_macro_sums_the_known_ones_and_is_incomplete() -> None:
    nutrition = nutrition_of([(PAPA, 100), (QUESO, 100)], servings=1)

    assert nutrition.total == Macros(377, 24, 19, pytest.approx(0.1))
    assert nutrition.incomplete


def test_a_macro_no_ingredient_knows_is_unknown() -> None:
    nutrition = nutrition_of([(QUESO, 50)], servings=0.5)

    assert nutrition.total.fat_g is None
    assert nutrition.per_serving == Macros(300, 22, 2, None)


def test_a_recipe_without_ingredients_is_zero_and_incomplete() -> None:
    nutrition = nutrition_of([], servings=4)

    assert nutrition.total == Macros(0, 0, 0, 0)
    assert nutrition.incomplete
