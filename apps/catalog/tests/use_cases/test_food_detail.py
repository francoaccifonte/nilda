import pytest

from apps.accounts.models import Household
from apps.accounts.public.dtos import HouseholdDTO
from apps.catalog.models import Food
from apps.catalog.tests.conftest import MakeFood
from apps.catalog.use_cases.food_detail import FoodDetail
from shared.use_case_errrors_mixin import NotFoundError

pytestmark = pytest.mark.django_db


def as_dto(household: Household) -> HouseholdDTO:
    return HouseholdDTO(household.id, household.name, household.time_zone)


def test_returns_a_curated_food(curated_food: MakeFood) -> None:
    tomate = curated_food("Tomate", kcal=18)

    use_case = FoodDetail.perform_or_raise(food_id=tomate.id, household=None)

    assert use_case.result == tomate


def test_returns_the_households_custom_food() -> None:
    home = Household.objects.create(name="Home")
    food = Food.objects.create(name="Alfajor", source="custom", household=home)

    use_case = FoodDetail.perform_or_raise(food_id=food.id, household=as_dto(home))

    assert use_case.result == food


def test_a_missing_food_is_not_found() -> None:
    [error] = FoodDetail.perform(food_id=0, household=None).errors

    assert isinstance(error, NotFoundError)


def test_another_households_food_is_not_found() -> None:
    home = Household.objects.create(name="Home")
    other = Household.objects.create(name="Other")
    food = Food.objects.create(name="Alfajor", source="custom", household=other)

    [error] = FoodDetail.perform(food_id=food.id, household=as_dto(home)).errors

    assert isinstance(error, NotFoundError)
