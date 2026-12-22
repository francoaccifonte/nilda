from datetime import date, time

from apps.accounts.public.meal_types import MealType
from apps.journal.domain.day import Line, day_of
from apps.journal.domain.line_unit import LineUnit
from apps.journal.domain.macros import Macros

DAY = date(2026, 12, 21)
KNOWN = Macros(100, 10, 20, 5, incomplete=False)
UNKNOWN_KCAL = Macros(None, 1, 2, 0.5, incomplete=True)


def line(
    id: int, meal_type: MealType, ate_at: time | None = None, totals: Macros = KNOWN
) -> Line:
    return Line(id, meal_type, ate_at, 1, "Arroz", 100, LineUnit.G, None, 100, totals)


def test_every_meal_type_is_shown_in_order_even_when_empty() -> None:
    day = day_of(DAY, [])

    assert day.date == DAY
    assert [meal.meal_type for meal in day.meals] == list(MealType)
    assert all(meal.lines == [] for meal in day.meals)
    assert day.totals == Macros(0, 0, 0, 0, incomplete=False)


def test_lines_are_sorted_by_time_with_untimed_lines_last() -> None:
    lines = [
        line(1, MealType.SNACK),
        line(2, MealType.SNACK, time(17)),
        line(3, MealType.SNACK, time(10, 30)),
        line(4, MealType.SNACK),
    ]

    snack = day_of(DAY, lines).meals[3]

    assert [x.id for x in snack.lines] == [3, 2, 1, 4]


def test_meals_and_the_day_total_their_lines() -> None:
    lines = [line(1, MealType.LUNCH), line(2, MealType.LUNCH), line(3, MealType.SNACK)]

    day = day_of(DAY, lines)

    assert day.meals[1].totals == Macros(200, 20, 40, 10, incomplete=False)
    assert day.meals[3].totals == KNOWN
    assert day.totals == Macros(300, 30, 60, 15, incomplete=False)


def test_an_unknown_value_makes_its_meal_and_the_day_incomplete() -> None:
    lines = [line(1, MealType.DINNER, totals=UNKNOWN_KCAL), line(2, MealType.LUNCH)]

    day = day_of(DAY, lines)

    assert day.meals[2].totals == Macros(None, 1, 2, 0.5, incomplete=True)
    assert day.meals[1].totals.incomplete is False
    assert day.totals == Macros(100, 11, 22, 5.5, incomplete=True)
