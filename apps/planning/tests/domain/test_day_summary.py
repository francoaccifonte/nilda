from datetime import date

from apps.planning.domain.day_summary import (
    UNKNOWN,
    DaySummary,
    Nutrition,
    day_summaries,
    of_food,
    of_serving,
)

MONDAY, TUESDAY = date(2026, 12, 21), date(2026, 12, 22)
MACROS = {"kcal": 200.0, "protein_g": 10.0, "carbs_g": 20.0, "fat_g": 5.0}


def test_a_food_scales_its_100_g() -> None:
    assert of_food(MACROS, 150) == Nutrition(300, 15, 30, 7.5, incomplete=False)


def test_a_food_with_an_unknown_macro_is_incomplete() -> None:
    nutrition = of_food(MACROS | {"fat_g": None}, 100)

    assert (nutrition.fat_g, nutrition.incomplete) == (None, True)


def test_a_serving_is_incomplete_when_its_recipe_is() -> None:
    assert of_serving(MACROS, incomplete=False) == Nutrition(
        200, 10, 20, 5, incomplete=False
    )
    assert of_serving(MACROS, incomplete=True).incomplete


def test_sums_each_day_of_the_range() -> None:
    meals = [
        (MONDAY, of_serving(MACROS, incomplete=False)),
        (MONDAY, of_food(MACROS, 50)),
        (TUESDAY, UNKNOWN),
    ]

    assert day_summaries(MONDAY, date(2026, 12, 23), meals) == [
        DaySummary(MONDAY, 300, 15, 30, 7.5, incomplete=False),
        DaySummary(TUESDAY, None, None, None, None, incomplete=True),
        DaySummary(date(2026, 12, 23), 0, 0, 0, 0, incomplete=False),
    ]


def test_a_note_only_meal_keeps_the_known_sum_but_marks_the_day() -> None:
    meals = [(MONDAY, of_food(MACROS, 100)), (MONDAY, UNKNOWN)]

    [day] = day_summaries(MONDAY, MONDAY, meals)

    assert (day.kcal, day.incomplete) == (200, True)
