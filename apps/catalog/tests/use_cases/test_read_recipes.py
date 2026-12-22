import pytest
from django.utils import timezone

from apps.accounts.models import Household
from apps.catalog.domain.quantity import Unit
from apps.catalog.domain.recipe_card import IngredientLine, IngredientPortion
from apps.catalog.domain.recipe_nutrition import Macros
from apps.catalog.models import Portion, Recipe, RecipeIngredient
from apps.catalog.tests.conftest import MakeFood
from apps.catalog.use_cases.read_recipes import ReadRecipes

pytestmark = pytest.mark.django_db


def test_weighs_the_ingredients_and_adds_up_the_macros(
    curated_food: MakeFood,
) -> None:
    home = Household.objects.create(name="Home")
    papa = curated_food("Papa", kcal=77, protein_g=2, carbs_g=17, fat_g=0)
    huevo = curated_food("Huevo", kcal=150, protein_g=12, carbs_g=1, fat_g=10)
    large = Portion.objects.create(food=huevo, description="1 large", grams=50)
    pure = Recipe.objects.create(
        household=home,
        name="Puré",
        servings=2,
        notes="Pisar",
        deleted_at=timezone.now(),
    )
    RecipeIngredient.objects.create(recipe=pure, food=papa, amount=0.5, unit="kg")
    RecipeIngredient.objects.create(
        recipe=pure, food=huevo, amount=2, unit="portion", portion=large
    )

    [card] = ReadRecipes.perform_or_raise(recipes=Recipe.objects.all()).result or []

    assert (card.id, card.name, card.servings, card.notes, card.deleted) == (
        pure.id,
        "Puré",
        2,
        "Pisar",
        True,
    )
    assert card.ingredients == [
        IngredientLine(papa.id, "Papa", 0.5, Unit.KG, None, 500),
        IngredientLine(
            huevo.id,
            "Huevo",
            2,
            Unit.PORTION,
            IngredientPortion(large.id, "1 large"),
            100,
        ),
    ]
    assert card.total == Macros(535, 22, 86, 10)
    assert card.per_serving == Macros(267.5, 11, 43, 5)
    assert not card.incomplete


def test_a_recipe_without_ingredients_is_incomplete() -> None:
    home = Household.objects.create(name="Home")
    Recipe.objects.create(household=home, name="Vacía", servings=1)

    [card] = ReadRecipes.perform_or_raise(recipes=Recipe.objects.all()).result or []

    assert (card.ingredients, card.incomplete) == ([], True)
