from collections.abc import Collection
from dataclasses import dataclass
from datetime import date, timedelta

from apps.accounts.public.meal_types import MealType


def current_window(
    today: date, start_weekday: int, length_days: int
) -> tuple[date, date]:
    """From the most recent `start_weekday` (today included), for `length_days`;
    weekdays count from Monday."""
    start = today - timedelta(days=(today.weekday() - start_weekday) % 7)
    return start, start + timedelta(days=length_days - 1)


def empty_slots(
    start: date,
    end: date,
    meal_types: Collection[MealType],
    filled: Collection[tuple[date, MealType]],
) -> int:
    """The (date, meal type) slots from `start` to `end` with no meal."""
    days = [start + timedelta(days=n) for n in range((end - start).days + 1)]
    return sum((day, m) not in filled for day in days for m in meal_types)


@dataclass(frozen=True)
class Window:
    start: date
    end: date
    meal_types: list[MealType]
    # Slots of `meal_types` in the window with no meal.
    empty: int
