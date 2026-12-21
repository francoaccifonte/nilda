import pytest
from django.core.exceptions import ValidationError

from apps.accounts.models import Household
from apps.catalog.models import Food
from apps.catalog.tests.conftest import member_request
from apps.catalog.use_cases.create_custom_food import CreateCustomFood
from shared.use_case_errrors_mixin import ForbiddenError

pytestmark = pytest.mark.django_db


def test_saves_the_label_per_100_g_for_the_household() -> None:
    home = Household.objects.create(name="Home")

    food = CreateCustomFood.perform_or_raise(
        request=member_request(home),
        name=" Alfajor ",
        grams=30,
        nutrients={"kcal": 120, "protein_g": 1.5, "fat_g": None},
    ).result

    assert food is not None
    assert (food.name, food.source, food.household_id) == ("Alfajor", "custom", home.id)
    assert (food.kcal, food.protein_g, food.fat_g) == (400, 5, None)
    assert food.search_name == "alfajor"


def test_a_name_alone_is_enough() -> None:
    home = Household.objects.create(name="Home")

    food = CreateCustomFood.perform_or_raise(
        request=member_request(home), name="Alfajor", grams=100, nutrients={}
    ).result

    assert food is not None
    assert food.kcal is None


def test_an_invalid_label_is_not_saved() -> None:
    home = Household.objects.create(name="Home")

    errors = CreateCustomFood.perform(
        request=member_request(home), name="", grams=0, nutrients={}
    ).errors

    assert all(isinstance(error, ValidationError) for error in errors)
    assert [e.messages for e in errors] == [  # type: ignore[attr-defined]
        ["Name is required"],
        ["Grams must be more than 0"],
    ]
    assert not Food.objects.exists()


def test_requires_an_active_household() -> None:
    [error] = CreateCustomFood.perform(
        request=member_request(None), name="Alfajor", grams=100, nutrients={}
    ).errors

    assert isinstance(error, ForbiddenError)
    assert not Food.objects.exists()
