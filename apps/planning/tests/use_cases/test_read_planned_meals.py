from datetime import date

import pytest
from django.core.exceptions import ValidationError

from apps.accounts.models import Household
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

    meals = ReadPlannedMeals.perform_or_raise(
        request=member_request(home), start=DAY, end=date(2026, 12, 24)
    ).result

    assert [m.note for m in meals or []] == ["Milanesas", "Asado", "Pastas"]


def test_a_one_day_range_reads_that_day(meal: MakeMeal, home: Household) -> None:
    meal(home)

    meals = ReadPlannedMeals.perform_or_raise(
        request=member_request(home), start=DAY, end=DAY
    ).result

    assert len(meals or []) == 1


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
