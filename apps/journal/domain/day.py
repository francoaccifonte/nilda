from dataclasses import dataclass
from datetime import date, time

from apps.accounts.public.meal_types import MealType
from apps.catalog.public.dtos import PortionDTO
from apps.catalog.public.units import Unit
from apps.journal.domain.macros import Macros, total


@dataclass(frozen=True)
class Line:
    id: int
    meal_type: MealType
    ate_at: time | None
    food_id: int
    food_name: str
    # As entered: `amount` `unit`s, or `amount` × `portion`.
    amount: float
    unit: Unit
    portion: PortionDTO | None
    grams: float
    totals: Macros


@dataclass(frozen=True)
class Meal:
    meal_type: MealType
    lines: list[Line]
    totals: Macros


@dataclass(frozen=True)
class Day:
    date: date
    meals: list[Meal]
    totals: Macros


def _order(line: Line) -> tuple[bool, time, int]:
    # Lines without a time go last, then in the order they were logged.
    return (line.ate_at is None, line.ate_at or time.min, line.id)


def day_of(day: date, lines: list[Line]) -> Day:
    """Every meal type, in order, each with its lines and totals."""
    meals = []
    for meal_type in MealType:
        own = sorted((x for x in lines if x.meal_type == meal_type), key=_order)
        meals.append(Meal(meal_type, own, total([x.totals for x in own])))
    return Day(day, meals, total([x.totals for x in lines]))
