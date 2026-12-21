from typing import Any

import pytest
from django.core.exceptions import ValidationError

from apps.accounts.models import Household
from apps.catalog.models import Food
from apps.catalog.tests.conftest import MakeFood, member_request
from apps.catalog.use_cases.update_custom_food import UpdateCustomFood
from shared.use_case_errrors_mixin import ForbiddenError, NotFoundError

pytestmark = pytest.mark.django_db

LABEL: dict[str, Any] = {
    "name": "Alfajor triple",
    "grams": 50,
    "nutrients": {"kcal": 200},
}


def alfajor(household: Household) -> Food:
    return Food.objects.create(
        name="Alfajor", source="custom", household=household, kcal=300, fat_g=10
    )


def test_replaces_name_and_nutrients_per_100_g() -> None:
    home = Household.objects.create(name="Home")
    food = alfajor(home)

    UpdateCustomFood.perform_or_raise(
        request=member_request(home), food_id=food.id, **LABEL
    )

    food.refresh_from_db()
    assert (food.name, food.search_name, food.kcal) == (
        "Alfajor triple",
        "alfajor triple",
        400,
    )
    assert food.fat_g is None


def test_an_invalid_label_changes_nothing() -> None:
    home = Household.objects.create(name="Home")
    food = alfajor(home)

    [error] = UpdateCustomFood.perform(
        request=member_request(home), food_id=food.id, **LABEL | {"name": " "}
    ).errors

    assert isinstance(error, ValidationError)
    food.refresh_from_db()
    assert food.name == "Alfajor"


def test_another_households_food_is_not_found() -> None:
    home = Household.objects.create(name="Home")
    food = alfajor(Household.objects.create(name="Other"))

    [error] = UpdateCustomFood.perform(
        request=member_request(home), food_id=food.id, **LABEL
    ).errors

    assert isinstance(error, NotFoundError)
    food.refresh_from_db()
    assert food.name == "Alfajor"


def test_a_curated_food_is_read_only(curated_food: MakeFood) -> None:
    home = Household.objects.create(name="Home")
    tomate = curated_food("Tomate", kcal=18)

    [error] = UpdateCustomFood.perform(
        request=member_request(home), food_id=tomate.id, **LABEL
    ).errors

    assert isinstance(error, ForbiddenError)
    assert str(error) == "Curated foods can't be edited"
    tomate.refresh_from_db()
    assert tomate.name == "Tomate"
