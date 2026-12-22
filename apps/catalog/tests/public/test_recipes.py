import pytest
from django.utils import timezone

from apps.accounts.models import Household
from apps.accounts.public.dtos import HouseholdDTO
from apps.catalog.public.dtos import ServingDTO
from apps.catalog.public.recipes import is_listed, servings_of
from apps.catalog.tests.conftest import MakeFood, MakeRecipe

pytestmark = pytest.mark.django_db


def dto(household: Household) -> HouseholdDTO:
    return HouseholdDTO(household.id, household.name, household.time_zone)


def test_is_listed_only_for_the_households_live_recipes(recipe: MakeRecipe) -> None:
    home = Household.objects.create(name="Home")
    tarta = recipe(home, "Tarta")
    pizza = recipe(home, "Pizza", deleted_at=timezone.now())
    guiso = recipe(Household.objects.create(name="Other"), "Guiso")

    assert is_listed(dto(home), tarta.id)
    assert not is_listed(dto(home), pizza.id)
    assert not is_listed(dto(home), guiso.id)


def test_servings_of_gives_macros_per_serving_deleted_included(
    recipe: MakeRecipe, curated_food: MakeFood
) -> None:
    home = Household.objects.create(name="Home")
    papa = curated_food("Papa", kcal=80, protein_g=2, carbs_g=16, fat_g=None)
    tarta = recipe(home, "Tarta", [(papa, 500)], servings=2, deleted_at=timezone.now())
    guiso = recipe(Household.objects.create(name="Other"), "Guiso")

    servings = servings_of(dto(home), [tarta.id, guiso.id])

    assert servings == {
        tarta.id: ServingDTO(tarta.id, "Tarta", 200, 5, 40, None, incomplete=True)
    }
