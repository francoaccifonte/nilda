from typing import Any

import pytest

from apps.accounts.domain.meal_types import MealType
from apps.accounts.domain.plan_defaults import PlanDefaults


def test_defaults_to_a_week_of_lunches_and_dinners_from_sunday() -> None:
    assert PlanDefaults() == PlanDefaults(6, 7, (MealType.LUNCH, MealType.DINNER))


@pytest.mark.parametrize(("start_weekday", "length_days"), [(0, 1), (6, 31)])
def test_the_bounds_are_accepted(start_weekday: int, length_days: int) -> None:
    PlanDefaults(start_weekday, length_days)


def test_meal_types_are_unique_and_in_the_order_of_the_day() -> None:
    chosen = (MealType.DINNER, MealType.BREAKFAST, MealType.DINNER)

    defaults = PlanDefaults(meal_types=chosen)

    assert defaults.meal_types == (MealType.BREAKFAST, MealType.DINNER)


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"start_weekday": -1}, "Start weekday"),
        ({"start_weekday": 7}, "Start weekday"),
        ({"length_days": 0}, "Length"),
        ({"length_days": 32}, "Length"),
        ({"meal_types": ()}, "at least one"),
        ({"meal_types": ("brunch",)}, "brunch"),
    ],
)
def test_invalid_values_are_rejected(changes: dict[str, Any], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        PlanDefaults(**changes)
