from collections.abc import Callable
from typing import Any

import pytest

from apps.accounts.models import Household
from apps.accounts.public.dtos import HouseholdDTO
from apps.accounts.public.tenancy import HouseholdRequest
from apps.catalog.models import Food, Recipe, RecipeIngredient

MakeFood = Callable[..., Food]


@pytest.fixture
def curated_food(db: None) -> MakeFood:
    """Saves a curated food; USDA ids count up from 1."""
    ids = iter(range(1, 1000))

    def make(name: str, **fields: Any) -> Food:
        return Food.objects.create(
            name=name, source=Food.Source.USDA, usda_id=next(ids), **fields
        )

    return make


def member_request(household: Household | None) -> HouseholdRequest:
    """A request whose active household is `household`."""
    request = HouseholdRequest()
    request.household = (
        HouseholdDTO(household.id, household.name, household.time_zone)
        if household
        else None
    )
    return request


MakeRecipe = Callable[..., Recipe]


@pytest.fixture
def recipe(db: None) -> MakeRecipe:
    """Saves a recipe of `household` with `(food, grams)` ingredients."""

    def make(
        household: Household,
        name: str,
        ingredients: list[tuple[Food, float]] = [],  # noqa: B006
        **fields: Any,
    ) -> Recipe:
        saved = Recipe.objects.create(
            household=household, name=name, **{"servings": 1} | fields
        )
        for food, grams in ingredients:
            RecipeIngredient.objects.create(
                recipe=saved, food=food, amount=grams, unit="g"
            )
        return saved

    return make
