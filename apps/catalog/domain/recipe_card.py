"""A recipe as shown: each ingredient as entered and weighed, the macros added up."""

from dataclasses import dataclass

from apps.catalog.domain.quantity import Unit
from apps.catalog.domain.recipe_nutrition import Macros


@dataclass(frozen=True)
class IngredientPortion:
    id: int
    description: str


@dataclass(frozen=True)
class IngredientLine:
    """As entered (`amount` `unit`s, or `amount` × `portion`), and its `grams`."""

    food_id: int
    food_name: str
    amount: float
    unit: Unit
    portion: IngredientPortion | None
    grams: float


@dataclass(frozen=True)
class RecipeCard:
    id: int
    name: str
    servings: float
    notes: str
    deleted: bool
    ingredients: list[IngredientLine]
    total: Macros
    per_serving: Macros
    # No ingredients, or some ingredient's food has an unknown macro.
    incomplete: bool
