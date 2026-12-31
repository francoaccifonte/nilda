from datetime import date

from ninja import Schema
from pydantic import Field

from apps.accounts.public.meal_types import MealType
from apps.catalog.public.units import Unit
from apps.planning.domain.meal_content import MealContent


class RecipeRefOut(Schema):
    id: int
    name: str
    deleted: bool


class RefOut(Schema):
    id: int
    name: str


class PlannedMealOut(Schema):
    """A recipe cooks `people` servings; a food's `amount` and `grams` are per
    person."""

    date: date
    meal_type: MealType
    people: int
    recipe: RecipeRefOut | None
    food: RefOut | None
    amount: float | None
    unit: Unit | None
    portion: RefOut | None
    grams: float | None
    note: str


class PlannedMealIn(Schema):
    """Replaces the slot's recipe, food and note; `people` left out (or null)
    keeps the slot's. A food's unit defaults to grams."""

    recipe_id: int | None = None
    food_id: int | None = None
    amount: float | None = None
    unit: Unit | None = None
    portion_id: int | None = None
    note: str = ""
    people: int | None = None

    def content(self) -> MealContent:
        unit = self.unit or (Unit.G if self.food_id is not None else None)
        return MealContent(
            self.recipe_id, self.food_id, self.amount, unit, self.portion_id, self.note
        )


class WindowOut(Schema):
    start: date = Field(serialization_alias="from")
    end: date = Field(serialization_alias="to")
    meal_types: list[MealType]
    empty: int
