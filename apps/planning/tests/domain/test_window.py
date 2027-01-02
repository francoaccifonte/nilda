from datetime import date

import pytest

from apps.accounts.public.meal_types import MealType
from apps.planning.domain.window import current_window, empty_slots

SUNDAY, MONDAY = 6, 0
LUNCH, DINNER = MealType.LUNCH, MealType.DINNER


@pytest.mark.parametrize(
    ("today", "start"),
    [
        # Wednesday, Sunday and Saturday.
        (date(2026, 12, 23), date(2026, 12, 20)),
        (date(2026, 12, 20), date(2026, 12, 20)),
        (date(2026, 12, 26), date(2026, 12, 20)),
    ],
)
def test_starts_on_the_most_recent_start_weekday(today: date, start: date) -> None:
    assert current_window(today, SUNDAY, 7) == (start, date(2026, 12, 26))


def test_lasts_length_days_across_months() -> None:
    assert current_window(date(2026, 12, 31), MONDAY, 5) == (
        date(2026, 12, 28),
        date(2027, 1, 1),
    )


def test_a_one_day_window_is_today_when_it_is_the_start_weekday() -> None:
    today = date(2026, 12, 28)

    assert current_window(today, MONDAY, 1) == (today, today)


def test_empty_slots_counts_slots_of_the_meal_types_without_a_meal() -> None:
    start, end = date(2026, 12, 20), date(2026, 12, 22)
    filled = {(start, LUNCH), (end, DINNER), (end, MealType.SNACK)}

    assert empty_slots(start, end, [LUNCH, DINNER], filled) == 4


def test_a_filled_window_has_no_empty_slots() -> None:
    day = date(2026, 12, 20)

    assert empty_slots(day, day, [LUNCH], {(day, LUNCH)}) == 0
