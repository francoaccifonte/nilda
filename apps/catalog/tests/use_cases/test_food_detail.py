import pytest

from apps.accounts.models import Household
from apps.catalog.models import Food
from apps.catalog.tests.conftest import MakeFood
from apps.catalog.use_cases.food_detail import FoodDetail
from shared.use_case_errrors_mixin import NotFoundError

pytestmark = pytest.mark.django_db


def test_returns_the_curated_food(curated_food: MakeFood) -> None:
    tomate = curated_food("Tomate", kcal=18)

    assert FoodDetail.perform_or_raise(food_id=tomate.id).result == tomate


def test_a_missing_food_is_not_found() -> None:
    [error] = FoodDetail.perform(food_id=0).errors

    assert isinstance(error, NotFoundError)


def test_a_custom_food_is_not_found() -> None:
    home = Household.objects.create(name="Home")
    food = Food.objects.create(name="Alfajor", source="custom", household=home)

    [error] = FoodDetail.perform(food_id=food.id).errors

    assert isinstance(error, NotFoundError)
