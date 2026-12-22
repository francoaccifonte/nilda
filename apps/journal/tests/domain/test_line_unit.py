import pytest

from apps.catalog.public.units import Unit
from apps.journal.domain.line_unit import (
    LineUnit,
    default_unit,
    food_unit,
    line_error,
)


def test_a_food_unit_is_the_catalogs() -> None:
    assert food_unit(LineUnit.PORTION) is Unit.PORTION


def test_servings_have_no_food_unit() -> None:
    with pytest.raises(AssertionError):
        food_unit(LineUnit.SERVING)


def test_recipes_default_to_servings_and_foods_to_grams() -> None:
    assert (default_unit(4), default_unit(None)) == (LineUnit.SERVING, LineUnit.G)


@pytest.mark.parametrize(
    ("food_id", "recipe_id", "unit"),
    [(1, None, LineUnit.KG), (None, 4, LineUnit.SERVING)],
)
def test_a_food_or_a_recipe_in_its_unit_is_fine(
    food_id: int | None, recipe_id: int | None, unit: LineUnit
) -> None:
    assert line_error(food_id, recipe_id, unit) is None


@pytest.mark.parametrize(
    ("food_id", "recipe_id", "unit", "error"),
    [
        (1, 4, LineUnit.G, "A line needs a food or a recipe, not both"),
        (None, None, LineUnit.G, "A line needs a food or a recipe, not both"),
        (None, 4, LineUnit.G, "Recipes are logged in servings"),
        (1, None, LineUnit.SERVING, "Servings are only for recipes"),
    ],
)
def test_rejects_lines_that_mix_them_up(
    food_id: int | None, recipe_id: int | None, unit: LineUnit, error: str
) -> None:
    assert line_error(food_id, recipe_id, unit) == error
