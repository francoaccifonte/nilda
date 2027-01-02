import pytest

from apps.accounts.models import Household
from apps.accounts.public.meal_types import MealType
from apps.catalog.models import Recipe
from apps.planning.models import PlannedMeal
from apps.planning.tests.conftest import DAY, MakeMeal, member_request
from apps.planning.use_cases.delete_planned_meal import DeletePlannedMeal
from shared.use_case_errrors_mixin import ForbiddenError, NotFoundError

pytestmark = pytest.mark.django_db


def test_empties_the_slot(meal: MakeMeal, home: Household) -> None:
    meal(home)
    lunch = meal(home, meal_type="lunch")

    DeletePlannedMeal.perform_or_raise(
        request=member_request(home), day=DAY, meal_type=MealType.DINNER
    )

    assert list(PlannedMeal.objects.all()) == [lunch]


def test_deleting_a_source_deletes_its_leftovers(
    meal: MakeMeal, home: Household, tarta: Recipe
) -> None:
    source = meal(home, recipe=tarta, note="")
    meal(home, date="2026-12-24", leftover_of=source, note="")

    DeletePlannedMeal.perform_or_raise(
        request=member_request(home), day=DAY, meal_type=MealType.DINNER
    )

    assert not PlannedMeal.objects.exists()


def test_an_empty_slot_is_not_found(home: Household) -> None:
    [error] = DeletePlannedMeal.perform(
        request=member_request(home), day=DAY, meal_type=MealType.DINNER
    ).errors

    assert isinstance(error, NotFoundError)


def test_another_households_meal_is_not_found(
    meal: MakeMeal, home: Household, other: Household
) -> None:
    meal(other)

    [error] = DeletePlannedMeal.perform(
        request=member_request(home), day=DAY, meal_type=MealType.DINNER
    ).errors

    assert isinstance(error, NotFoundError)
    assert PlannedMeal.objects.count() == 1


def test_needs_a_household() -> None:
    [error] = DeletePlannedMeal.perform(
        request=member_request(None), day=DAY, meal_type=MealType.DINNER
    ).errors

    assert isinstance(error, ForbiddenError)
