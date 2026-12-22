import pytest
from django.core.exceptions import ValidationError

from apps.accounts.models import Household
from apps.catalog.domain.recipe import IngredientDraft, RecipeDraft
from apps.catalog.models import Recipe
from apps.catalog.tests.conftest import MakeFood, member_request
from apps.catalog.use_cases.create_recipe import CreateRecipe
from shared.use_case_errrors_mixin import ForbiddenError

pytestmark = pytest.mark.django_db


def test_saves_the_recipe_with_its_ingredients(curated_food: MakeFood) -> None:
    home = Household.objects.create(name="Home")
    papa = curated_food("Papa")
    draft = RecipeDraft(" Puré ", 2, "Pisar", [IngredientDraft(papa.id, 500)])

    card = CreateRecipe.perform_or_raise(
        request=member_request(home), draft=draft
    ).result

    assert card is not None
    recipe = Recipe.objects.get(id=card.id)
    assert (recipe.household, recipe.name, recipe.servings, recipe.notes) == (
        home,
        "Puré",
        2,
        "Pisar",
    )
    [ingredient] = recipe.ingredients.all()
    assert (ingredient.food, ingredient.amount, ingredient.unit) == (papa, 500, "g")
    assert [i.grams for i in card.ingredients] == [500]


def test_an_invalid_draft_saves_nothing(curated_food: MakeFood) -> None:
    home = Household.objects.create(name="Home")

    errors = CreateRecipe.perform(
        request=member_request(home),
        draft=RecipeDraft("Puré", 0, ingredients=[IngredientDraft(0, 1)]),
    ).errors

    # The draft's own errors come first; foods are looked up only once they're fixed.
    assert [str(e.messages[0]) for e in errors if isinstance(e, ValidationError)] == [
        "Servings must be more than 0"
    ]
    assert not Recipe.objects.filter(household=home).exists()


def test_an_unknown_food_saves_nothing() -> None:
    home = Household.objects.create(name="Home")

    [error] = CreateRecipe.perform(
        request=member_request(home),
        draft=RecipeDraft("Puré", 1, ingredients=[IngredientDraft(0, 1)]),
    ).errors

    assert isinstance(error, ValidationError)
    assert error.messages == ["Unknown food"]
    assert not Recipe.objects.filter(household=home).exists()


def test_needs_a_household() -> None:
    [error] = CreateRecipe.perform(
        request=member_request(None), draft=RecipeDraft("Puré", 1)
    ).errors

    assert isinstance(error, ForbiddenError)
