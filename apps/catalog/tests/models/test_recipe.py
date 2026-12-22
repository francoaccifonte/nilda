import pytest
from django.db import IntegrityError
from django.utils import timezone

from apps.accounts.models import Household
from apps.accounts.public.dtos import HouseholdDTO
from apps.catalog.models import Food, Recipe, RecipeIngredient

pytestmark = pytest.mark.django_db


@pytest.fixture
def home() -> Household:
    return Household.objects.create(name="Home")


def dto(household: Household) -> HouseholdDTO:
    return HouseholdDTO(household.id, household.name, household.time_zone)


def test_stores_a_searchable_name(home: Household) -> None:
    recipe = Recipe.objects.create(household=home, name="Tarta de Jamón", servings=2)

    assert recipe.search_name == "tarta de jamon"
    assert str(recipe) == "Tarta de Jamón"


@pytest.mark.parametrize("servings", [0, -1, float("inf"), float("nan")])
def test_rejects_unstorable_servings(home: Household, servings: float) -> None:
    with pytest.raises(IntegrityError):
        Recipe.objects.create(household=home, name="Tarta", servings=servings)


def test_listed_leaves_out_deleted_and_other_households(home: Household) -> None:
    tarta = Recipe.objects.create(household=home, name="Tarta", servings=2)
    Recipe.objects.create(
        household=home, name="Pizza", servings=2, deleted_at=timezone.now()
    )
    other = Household.objects.create(name="Other")
    Recipe.objects.create(household=other, name="Guiso", servings=4)

    assert list(Recipe.objects.listed(dto(home))) == [tarta]


def test_nutrition_sums_the_ingredients_per_serving(home: Household) -> None:
    papa = Food.objects.create(
        name="Papa", source="usda", usda_id=1, kcal=77, protein_g=2, carbs_g=17, fat_g=0
    )
    recipe = Recipe.objects.create(household=home, name="Puré", servings=2)
    RecipeIngredient.objects.create(recipe=recipe, food=papa, amount=0.5, unit="kg")

    assert recipe.nutrition.total.kcal == 385
    assert recipe.nutrition.per_serving.kcal == 192.5
    assert not recipe.nutrition.incomplete
