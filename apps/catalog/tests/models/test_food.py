from typing import Any

import pytest
from django.db import IntegrityError

from apps.accounts.models import Household
from apps.accounts.public.dtos import HouseholdDTO
from apps.catalog.models import Food

pytestmark = pytest.mark.django_db


def test_saving_stores_the_name_as_search_compares_it() -> None:
    food = Food.objects.create(name="Puré de Tomate", source="usda", usda_id=1)

    assert food.search_name == "pure de tomate"


def test_nutrients_default_to_unknown() -> None:
    food = Food.objects.create(name="Agua", source="usda", usda_id=1)

    assert food.kcal is None
    assert food.sodium_mg is None


def test_a_usda_food_is_stored_once() -> None:
    Food.objects.create(name="Tomate", source="usda", usda_id=1)

    with pytest.raises(IntegrityError):
        Food.objects.create(name="Tomate perita", source="usda", usda_id=1)


@pytest.mark.parametrize(
    "fields",
    [
        {"source": "usda"},
        {"source": "usda", "usda_id": 1, "household": True},
        {"source": "custom"},
        {"source": "custom", "usda_id": 1, "household": True},
        {"source": "off", "usda_id": 1},
    ],
)
def test_the_source_matches_the_owner(fields: dict[str, Any]) -> None:
    if fields.pop("household", False):
        fields["household"] = Household.objects.create(name="Home")

    with pytest.raises(IntegrityError):
        Food.objects.create(name="Tomate", **fields)


@pytest.mark.parametrize("kcal", [-1, float("nan"), float("inf")])
def test_nutrients_are_finite_and_non_negative(kcal: float) -> None:
    with pytest.raises(IntegrityError):
        Food.objects.create(name="Tomate", source="usda", usda_id=1, kcal=kcal)


def test_a_name_that_grows_when_normalized_is_searchable() -> None:
    food = Food.objects.create(name="ﬁ" * 200, source="usda", usda_id=1)

    assert food.search_name == "fi" * 200


def test_a_custom_food_belongs_to_a_household() -> None:
    home = Household.objects.create(name="Home")

    food = Food.objects.create(name="Alfajor", source="custom", household=home)

    assert food.household == home


def test_is_shown_by_name() -> None:
    assert str(Food(name="Tomate")) == "Tomate"


def test_visible_to_shows_curated_and_own_custom_foods() -> None:
    home = Household.objects.create(name="Home")
    other = Household.objects.create(name="Other")
    tomate = Food.objects.create(name="Tomate", source="usda", usda_id=1)
    mine = Food.objects.create(name="Alfajor", source="custom", household=home)
    Food.objects.create(name="Budín", source="custom", household=other)

    visible = Food.objects.visible_to(HouseholdDTO(home.id, home.name, "UTC"))

    assert set(visible) == {tomate, mine}


def test_without_a_household_only_curated_foods_are_visible() -> None:
    home = Household.objects.create(name="Home")
    tomate = Food.objects.create(name="Tomate", source="usda", usda_id=1)
    Food.objects.create(name="Alfajor", source="custom", household=home)

    assert list(Food.objects.visible_to(None)) == [tomate]
