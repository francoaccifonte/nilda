import pytest
from django.utils import timezone

from apps.accounts.models import Household
from apps.accounts.public.dtos import HouseholdDTO
from apps.catalog.public.dtos import RecipeNameDTO, ServingDTO
from apps.catalog.public.recipes import is_listed, names_of, per_serving_of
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


def test_per_serving_of_gives_macros_per_serving_deleted_included(
    recipe: MakeRecipe, curated_food: MakeFood
) -> None:
    home = Household.objects.create(name="Home")
    papa = curated_food("Papa", kcal=80, protein_g=2, carbs_g=16, fat_g=None)
    tarta = recipe(home, "Tarta", [(papa, 500)], servings=2, deleted_at=timezone.now())
    guiso = recipe(Household.objects.create(name="Other"), "Guiso")

    servings = per_serving_of(dto(home), [tarta.id, guiso.id])

    assert servings == {
        tarta.id: ServingDTO(tarta.id, "Tarta", 200, 5, 40, None, incomplete=True)
    }


def test_names_of_tells_deleted_recipes_and_leaves_out_other_households(
    recipe: MakeRecipe,
) -> None:
    home = Household.objects.create(name="Home")
    tarta = recipe(home, "Tarta")
    pizza = recipe(home, "Pizza", deleted_at=timezone.now())
    guiso = recipe(Household.objects.create(name="Other"), "Guiso")

    assert names_of(dto(home), [tarta.id, pizza.id, guiso.id]) == {
        tarta.id: RecipeNameDTO(tarta.id, "Tarta", False),
        pizza.id: RecipeNameDTO(pizza.id, "Pizza", True),
    }
