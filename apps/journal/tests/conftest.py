from collections.abc import Callable
from datetime import date
from typing import Any

import pytest

from apps.accounts.models import Household, User
from apps.accounts.public.dtos import HouseholdDTO
from apps.accounts.public.tenancy import HouseholdRequest
from apps.catalog.models import Food, Recipe, RecipeIngredient
from apps.journal.models import LogItem

DAY = date(2026, 12, 21)

LogLine = Callable[..., LogItem]


@pytest.fixture
def ana(db: None) -> User:
    return User.objects.create_user("ana@example.com")


@pytest.fixture
def home(db: None) -> Household:
    return Household.objects.create(name="Home")


@pytest.fixture
def tomate(db: None) -> Food:
    return Food.objects.create(
        name="Tomate", source="usda", usda_id=1, kcal=18, protein_g=1, carbs_g=4
    )


@pytest.fixture
def tarta(home: Household, tomate: Food) -> Recipe:
    """4 servings of 400 g of tomate: 18 kcal, 1 g of protein a serving."""
    recipe = Recipe.objects.create(household=home, name="Tarta", servings=4)
    RecipeIngredient.objects.create(recipe=recipe, food=tomate, amount=400, unit="g")
    return recipe


@pytest.fixture
def log_line(db: None) -> LogLine:
    """Saves a lunch line of 100 g on `DAY`; fields override the defaults."""

    def make(
        user: User, household: Household, food: Food | None, **fields: Any
    ) -> LogItem:
        defaults = {"date": DAY, "meal_type": "lunch", "amount": 100}
        return LogItem.objects.create(
            user=user, household=household, food=food, **defaults | fields
        )

    return make


def member_request(user: User, household: Household | None) -> HouseholdRequest:
    """A request by `user` whose active household is `household`."""
    request = HouseholdRequest()
    request.user = user
    request.household = (
        HouseholdDTO(household.id, household.name, household.time_zone)
        if household
        else None
    )
    return request
