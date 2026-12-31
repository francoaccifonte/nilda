from dataclasses import dataclass
from datetime import date

from apps.accounts.public.meal_types import MealType
from apps.catalog.public.units import Unit
from apps.planning.domain.leftovers import Slot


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
    `amount` (and its `grams`) is per person. A leftover shows its source's
    recipe; a recipe meal cooks `cooked_servings`, its leftovers included."""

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
    leftover_of: Slot | None
    cooked_servings: int | None
