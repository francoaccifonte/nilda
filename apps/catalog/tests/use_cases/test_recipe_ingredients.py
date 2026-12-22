import pytest

from apps.accounts.models import Household
from apps.accounts.public.dtos import HouseholdDTO
from apps.catalog.domain.quantity import Unit
from apps.catalog.domain.recipe import IngredientDraft
from apps.catalog.models import Food, Portion
from apps.catalog.tests.conftest import MakeFood, MakeRecipe
from apps.catalog.use_cases.recipe_ingredients import (
    ingredient_errors,
    replace_ingredients,
)

pytestmark = pytest.mark.django_db


@pytest.fixture
def home() -> HouseholdDTO:
    household = Household.objects.create(name="Home")
    return HouseholdDTO(household.id, household.name, household.time_zone)


def test_curated_and_own_custom_foods_are_fine(
    home: HouseholdDTO, curated_food: MakeFood
) -> None:
    huevo = curated_food("Huevo")
    large = Portion.objects.create(food=huevo, description="1 large", grams=50)
    alfajor = Food.objects.create(name="Alfajor", source="custom", household_id=home.id)

    errors = ingredient_errors(
        home,
        [
            IngredientDraft(huevo.id, 2, Unit.PORTION, large.id),
            IngredientDraft(alfajor.id, 1, Unit.KG),
        ],
    )

    assert errors == []


def test_another_households_food_is_unknown(home: HouseholdDTO) -> None:
    other = Household.objects.create(name="Other")
    alfajor = Food.objects.create(name="Alfajor", source="custom", household=other)

    errors = ingredient_errors(
        home, [IngredientDraft(alfajor.id, 1), IngredientDraft(0, 1)]
    )

    assert errors == ["Unknown food"]


def test_a_portion_of_another_food_is_unknown(
    home: HouseholdDTO, curated_food: MakeFood
) -> None:
    huevo, papa = curated_food("Huevo"), curated_food("Papa")
    large = Portion.objects.create(food=huevo, description="1 large", grams=50)

    errors = ingredient_errors(
        home,
        [
            IngredientDraft(papa.id, 1, Unit.PORTION, large.id),
            IngredientDraft(papa.id, 1, Unit.PORTION, 0),
        ],
    )

    assert errors == ["Unknown portion"]


def test_an_amount_weighing_more_than_floats_hold_is_rejected(
    home: HouseholdDTO, curated_food: MakeFood
) -> None:
    papa = curated_food("Papa")

    errors = ingredient_errors(home, [IngredientDraft(papa.id, 1e306, Unit.KG)])

    assert errors == ["Amount must be a finite number"]


def test_replace_ingredients_drops_the_old_ones(
    home: HouseholdDTO, curated_food: MakeFood, recipe: MakeRecipe
) -> None:
    papa, huevo = curated_food("Papa"), curated_food("Huevo")
    tarta = recipe(Household.objects.get(id=home.id), "Tarta", [(papa, 100)])

    replace_ingredients(tarta, [IngredientDraft(huevo.id, 0.1, Unit.KG)])

    [ingredient] = tarta.ingredients.all()
    assert (ingredient.food, ingredient.amount, ingredient.unit) == (huevo, 0.1, "kg")
