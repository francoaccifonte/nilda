from dataclasses import dataclass
from datetime import date

from apps.accounts.public.meal_types import MealType
from apps.catalog.public.units import Unit


@dataclass(frozen=True)
class RecipeRef:
    id: int
    name: str
    deleted: bool


@dataclass(frozen=True)
class Ref:
    id: int
    name: str


@dataclass(frozen=True)
class PlannedMealCard:
    """A planned meal as read: a recipe cooks `people` servings; a food's
    `amount` (and its `grams`) is per person."""

    date: date
    meal_type: MealType
    people: int
    recipe: RecipeRef | None
    food: Ref | None
    amount: float | None
    unit: Unit | None
    portion: Ref | None
    grams: float | None
    note: str
