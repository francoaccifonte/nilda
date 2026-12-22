"""What a log line's amount counts: a food's grams, kilograms or portions, or a
recipe's servings."""

from enum import StrEnum

from apps.catalog.public.units import Unit


class LineUnit(StrEnum):
    G = "g"
    KG = "kg"
    PORTION = "portion"
    SERVING = "serving"


def food_unit(unit: LineUnit) -> Unit:
    """The catalog's unit for a food line."""
    assert unit is not LineUnit.SERVING
    return Unit(unit.value)


def default_unit(recipe_id: int | None) -> LineUnit:
    return LineUnit.SERVING if recipe_id is not None else LineUnit.G


def line_error(
    food_id: int | None, recipe_id: int | None, unit: LineUnit
) -> str | None:
    """A line has a food or a recipe; a recipe's amount is in servings."""
    if (food_id is None) == (recipe_id is None):
        return "A line needs a food or a recipe, not both"
    if recipe_id is not None and unit is not LineUnit.SERVING:
        return "Recipes are logged in servings"
    if food_id is not None and unit is LineUnit.SERVING:
        return "Servings are only for recipes"
    return None
