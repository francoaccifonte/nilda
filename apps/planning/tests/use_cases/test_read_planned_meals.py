from datetime import date

import pytest
from django.core.exceptions import ValidationError

from apps.accounts.models import Household
from apps.catalog.models import Food, Recipe
from apps.planning.domain.day_summary import DaySummary
from apps.planning.tests.conftest import DAY, MakeMeal, member_request
from apps.planning.use_cases.read_planned_meals import ReadPlannedMeals
from shared.use_case_errrors_mixin import ForbiddenError

pytestmark = pytest.mark.django_db


def test_reads_the_households_meals_in_range_in_order(
    meal: MakeMeal, home: Household, other: Household
) -> None:
    meal(home, date="2026-12-24", note="Pastas")
    meal(home, meal_type="lunch", note="Milanesas")
    meal(home, note="Asado")
    meal(home, date="2026-12-25", note="Out of range")
    meal(other, meal_type="breakfast", note="Theirs")

    planned = ReadPlannedMeals.perform_or_raise(
        request=member_request(home), start=DAY, end=date(2026, 12, 24)
    ).result

    assert planned is not None
    assert [d.date for d in planned.days] == [DAY, date(2026, 12, 24)]
    assert [m.note for m in planned.meals] == ["Milanesas", "Asado", "Pastas"]


def test_a_one_day_range_reads_that_day(meal: MakeMeal, home: Household) -> None:
    meal(home)

    planned = ReadPlannedMeals.perform_or_raise(
        request=member_request(home), start=DAY, end=DAY
    ).result

    assert planned is not None
    assert (len(planned.meals), len(planned.days)) == (1, 1)


def read_day(household: Household) -> DaySummary:
    planned = ReadPlannedMeals.perform_or_raise(
        request=member_request(household), start=DAY, end=DAY
    ).result
    assert planned is not None
    [day] = planned.days
    return day


def test_a_day_sums_one_persons_recipe_food_and_leftovers(
    meal: MakeMeal, home: Household, ensalada: Recipe, tomate: Food
) -> None:
    source = meal(home, date="2026-12-22", recipe=ensalada, note="", people=4)
    meal(home, meal_type="lunch", leftover_of=source, note="")
    meal(home, food=tomate, amount=200, unit="g", note="", people=3)

    day = read_day(home)

    # A serving of ensalada (36 kcal, 2 g of protein) plus 200 g of tomate.
    assert (day.kcal, day.protein_g, day.carbs_g, day.fat_g) == (72, 4, 16, 0)
    assert not day.incomplete


def test_a_note_only_meal_marks_the_day_incomplete(
    meal: MakeMeal, home: Household, tomate: Food
) -> None:
    meal(home, meal_type="lunch", food=tomate, amount=100, unit="g", note="")
    meal(home)

    day = read_day(home)

    assert (day.kcal, day.incomplete) == (18, True)


def test_an_incomplete_recipe_or_food_marks_the_day_incomplete(
    meal: MakeMeal, home: Household, other: Household, tarta: Recipe, pizza: Food
) -> None:
    meal(home, meal_type="lunch", recipe=tarta, note="")
    meal(other, food=pizza, amount=100, unit="g", note="")

    assert read_day(home).incomplete
    assert read_day(other).incomplete


def test_to_before_from_is_rejected(home: Household) -> None:
    [error] = ReadPlannedMeals.perform(
        request=member_request(home), start=DAY, end=date(2026, 12, 22)
    ).errors

    assert isinstance(error, ValidationError)
    assert error.messages == ["to must be on or after from"]


def test_needs_a_household() -> None:
    [error] = ReadPlannedMeals.perform(
        request=member_request(None), start=DAY, end=DAY
    ).errors

    assert isinstance(error, ForbiddenError)
