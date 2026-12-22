import pytest
from django.utils import timezone

from apps.accounts.models import Household
from apps.accounts.public.dtos import HouseholdDTO
from apps.catalog.tests.conftest import MakeFood, MakeRecipe
from apps.catalog.use_cases.search_recipes import SearchRecipes
from shared.use_case_errrors_mixin import ForbiddenError

pytestmark = pytest.mark.django_db


@pytest.fixture
def home() -> Household:
    return Household.objects.create(name="Home")


def names(
    household: Household, query: str = "", incomplete: bool | None = None
) -> list[str]:
    dto = HouseholdDTO(household.id, household.name, household.time_zone)
    result = SearchRecipes.perform_or_raise(
        household=dto, query=query, incomplete=incomplete
    ).result
    assert result is not None
    return [recipe.name for recipe in result]


def test_lists_the_households_recipes_by_name(
    home: Household, recipe: MakeRecipe
) -> None:
    recipe(home, "Tarta de jamón")
    recipe(home, "Guiso")
    recipe(home, "Pizza", deleted_at=timezone.now())
    recipe(Household.objects.create(name="Other"), "Milanesa")

    assert names(home) == ["Guiso", "Tarta de jamón"]


def test_matches_every_word_ignoring_case_and_accents(
    home: Household, recipe: MakeRecipe
) -> None:
    recipe(home, "Tarta de jamón y queso")
    recipe(home, "Tarta de verdura")

    assert names(home, query="JAMON tarta") == ["Tarta de jamón y queso"]


def test_filters_by_incomplete(
    home: Household, recipe: MakeRecipe, curated_food: MakeFood
) -> None:
    papa = curated_food("Papa", kcal=77, protein_g=2, carbs_g=17, fat_g=0.1)
    queso = curated_food("Queso", kcal=300)
    recipe(home, "Puré", [(papa, 500)])
    recipe(home, "Gratín", [(papa, 500), (queso, 100)])
    recipe(home, "Vacía")

    assert names(home, incomplete=True) == ["Gratín", "Vacía"]
    assert names(home, incomplete=False) == ["Puré"]


def test_needs_a_household() -> None:
    [error] = SearchRecipes.perform(household=None).errors

    assert isinstance(error, ForbiddenError)
