from collections.abc import Callable
from datetime import date
from typing import Any

import pytest

from apps.accounts.models import Household, User
from apps.accounts.public.dtos import HouseholdDTO
from apps.accounts.public.tenancy import HouseholdRequest
from apps.catalog.models import Food, Portion, Recipe
from apps.planning.models import PlannedMeal

DAY = date(2026, 12, 23)

MakeMeal = Callable[..., PlannedMeal]


@pytest.fixture
def home(db: None) -> Household:
    return Household.objects.create(name="Home")


@pytest.fixture
def other(db: None) -> Household:
    return Household.objects.create(name="Other")


@pytest.fixture
def pizza(db: None) -> Food:
    return Food.objects.create(name="Pizza", source="usda", usda_id=1)


@pytest.fixture
def slice_(pizza: Food) -> Portion:
    return Portion.objects.create(food=pizza, description="1 slice", grams=100)


@pytest.fixture
def tarta(home: Household) -> Recipe:
    return Recipe.objects.create(household=home, name="Tarta", servings=4)


@pytest.fixture
def meal(db: None) -> MakeMeal:
    """Saves a note-only dinner for 2 on `DAY`; fields override the defaults."""

    def make(household: Household, **fields: Any) -> PlannedMeal:
        defaults = {"date": DAY, "meal_type": "dinner", "people": 2, "note": "Asado"}
        return PlannedMeal.objects.create(household=household, **defaults | fields)

    return make


def member_request(household: Household | None) -> HouseholdRequest:
    """A request whose active household is `household`."""
    request = HouseholdRequest()
    request.user = User()
    request.household = (
        HouseholdDTO(household.id, household.name, household.time_zone)
        if household
        else None
    )
    return request


def dto(household: Household) -> HouseholdDTO:
    return HouseholdDTO(household.id, household.name, household.time_zone)
