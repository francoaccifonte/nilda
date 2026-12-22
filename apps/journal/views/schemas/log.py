from datetime import date, time

from ninja import Schema
from pydantic import field_validator

from apps.accounts.public.meal_types import MealType
from apps.catalog.public.units import Unit


class TotalsOut(Schema):
    """Sums of the known values; `incomplete` when some value is unknown."""

    kcal: float | None
    protein_g: float | None
    carbs_g: float | None
    fat_g: float | None
    incomplete: bool


class LinePortionOut(Schema):
    id: int
    description: str


class LineOut(Schema):
    """As entered (`amount` `unit`s, or `amount` × `portion`), and its `grams`."""

    id: int
    meal_type: MealType
    ate_at: time | None
    food_id: int
    food_name: str
    amount: float
    unit: Unit
    portion: LinePortionOut | None
    grams: float
    totals: TotalsOut


class MealOut(Schema):
    meal_type: MealType
    lines: list[LineOut]
    totals: TotalsOut


class DayOut(Schema):
    date: date
    meals: list[MealOut]
    totals: TotalsOut


class LogItemIn(Schema):
    meal_type: MealType
    food_id: int
    amount: float
    unit: Unit = Unit.G
    portion_id: int | None = None
    ate_at: time | None = None


class LogItemUpdate(Schema):
    """Fields left out stay as they are; only `ate_at` and `portion_id` can be
    cleared with null."""

    food_id: int | None = None
    amount: float | None = None
    unit: Unit | None = None
    portion_id: int | None = None
    meal_type: MealType | None = None
    ate_at: time | None = None

    @field_validator("food_id", "amount", "unit", "meal_type")
    @classmethod
    def not_null(cls, value: object) -> object:
        # Runs on given values only: a left-out field keeps its default.
        if value is None:
            raise ValueError("can't be null")
        return value
