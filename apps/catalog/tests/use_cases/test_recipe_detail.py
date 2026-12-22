import pytest
from django.utils import timezone

from apps.accounts.models import Household
from apps.accounts.public.dtos import HouseholdDTO
from apps.catalog.tests.conftest import MakeRecipe
from apps.catalog.use_cases.recipe_detail import RecipeDetail
from shared.use_case_errrors_mixin import ForbiddenError, NotFoundError

pytestmark = pytest.mark.django_db


def dto(household: Household) -> HouseholdDTO:
    return HouseholdDTO(household.id, household.name, household.time_zone)


def test_reads_a_recipe_even_once_deleted(recipe: MakeRecipe) -> None:
    home = Household.objects.create(name="Home")
    tarta = recipe(home, "Tarta", deleted_at=timezone.now())

    result = RecipeDetail.perform_or_raise(recipe_id=tarta.id, household=dto(home))

    assert result.result is not None
    assert (result.result.id, result.result.deleted) == (tarta.id, True)


def test_another_households_recipe_is_not_found(recipe: MakeRecipe) -> None:
    home = Household.objects.create(name="Home")
    tarta = recipe(Household.objects.create(name="Other"), "Tarta")

    [error] = RecipeDetail.perform(recipe_id=tarta.id, household=dto(home)).errors

    assert isinstance(error, NotFoundError)


def test_needs_a_household() -> None:
    [error] = RecipeDetail.perform(recipe_id=1, household=None).errors

    assert isinstance(error, ForbiddenError)
