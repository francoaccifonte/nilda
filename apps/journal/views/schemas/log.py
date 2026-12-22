from datetime import date, time

from ninja import Schema
from pydantic import field_validator

from apps.accounts.public.meal_types import MealType


class TotalsOut(Schema):
    """Sums of the known values; `incomplete` when some value is unknown."""

    kcal: float | None
    protein_g: float | None
    carbs_g: float | None
    fat_g: float | None
    incomplete: bool


class LineOut(Schema):
    id: int
    meal_type: MealType
    ate_at: time | None
    food_id: int
    food_name: str
    amount: float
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
    ate_at: time | None = None


class LogItemUpdate(Schema):
    """Fields left out stay as they are; only `ate_at` can be cleared with null."""

    food_id: int | None = None
    amount: float | None = None
    meal_type: MealType | None = None
    ate_at: time | None = None

    @field_validator("food_id", "amount", "meal_type")
    @classmethod
    def not_null(cls, value: object) -> object:
        # Runs on given values only: a left-out field keeps its default.
        if value is None:
            raise ValueError("can't be null")
        return value
