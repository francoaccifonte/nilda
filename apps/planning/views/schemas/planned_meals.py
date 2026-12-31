from datetime import date

from ninja import Schema
from pydantic import Field

from apps.accounts.public.meal_types import MealType
from apps.catalog.public.units import Unit
from apps.planning.domain.leftovers import LeftoverTarget, Slot
from apps.planning.domain.meal_content import MealContent


class RecipeRefOut(Schema):
    id: int
    name: str
    deleted: bool


class RefOut(Schema):
    id: int
    name: str


class SlotOut(Schema):
    date: date
    meal_type: MealType


class PlannedMealOut(Schema):
    """A recipe cooks `people` servings; a food's `amount` and `grams` are per
    person. A leftover shows its source's recipe; a recipe meal cooks
    `cooked_servings`, its leftovers included."""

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
    leftover_of: SlotOut | None
    cooked_servings: int | None


class DayOut(Schema):
    """What each person eats; a macro is null when no meal of the day knows it."""

    date: date
    kcal: float | None
    protein_g: float | None
    carbs_g: float | None
    fat_g: float | None
    incomplete: bool


class PlannedRangeOut(Schema):
    meals: list[PlannedMealOut]
    days: list[DayOut]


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


class LeftoverTargetIn(Schema):
    date: date
    meal_type: MealType
    people: int | None = None


class LeftoversIn(Schema):
    """Replaces the meal's leftovers; `people` left out (or null): a new
    leftover takes the source's, an existing one keeps its own."""

    targets: list[LeftoverTargetIn]

    def leftover_targets(self) -> list[LeftoverTarget]:
        return [
            LeftoverTarget(Slot(t.date, t.meal_type), t.people) for t in self.targets
        ]
