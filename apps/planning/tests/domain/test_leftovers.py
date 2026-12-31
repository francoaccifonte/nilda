from datetime import date

import pytest

from apps.accounts.public.meal_types import MealType
from apps.planning.domain.leftovers import LeftoverTarget, Slot, target_errors

MONDAY_DINNER = Slot(date(2026, 12, 21), MealType.DINNER)


@pytest.mark.parametrize(
    ("slot", "after"),
    [
        (Slot(date(2026, 12, 22), MealType.BREAKFAST), True),
        (Slot(date(2026, 12, 21), MealType.SNACK), True),
        (MONDAY_DINNER, False),
        (Slot(date(2026, 12, 21), MealType.LUNCH), False),
        (Slot(date(2026, 12, 20), MealType.SNACK), False),
    ],
)
def test_is_after_by_date_then_meal_type(slot: Slot, after: bool) -> None:
    assert slot.is_after(MONDAY_DINNER) is after


def test_later_distinct_targets_are_fine() -> None:
    targets = [
        LeftoverTarget(Slot(date(2026, 12, 22), MealType.LUNCH), 2),
        LeftoverTarget(Slot(date(2026, 12, 22), MealType.DINNER)),
    ]

    assert target_errors(MONDAY_DINNER, targets) == []


@pytest.mark.parametrize(
    ("targets", "error"),
    [
        ([LeftoverTarget(MONDAY_DINNER)], "Leftovers must be in later slots"),
        (
            [LeftoverTarget(Slot(date(2026, 12, 21), MealType.LUNCH))],
            "Leftovers must be in later slots",
        ),
        (
            [LeftoverTarget(Slot(date(2026, 12, 22), MealType.LUNCH))] * 2,
            "Each target slot can be listed once",
        ),
        (
            [LeftoverTarget(Slot(date(2026, 12, 22), MealType.LUNCH), 0)],
            "People must be at least 1",
        ),
    ],
)
def test_rejects_targets(targets: list[LeftoverTarget], error: str) -> None:
    assert target_errors(MONDAY_DINNER, targets) == [error]
