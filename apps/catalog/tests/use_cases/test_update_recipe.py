import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.accounts.models import Household
from apps.catalog.domain.quantity import Unit
from apps.catalog.domain.recipe import IngredientDraft, RecipeDraft
from apps.catalog.tests.conftest import MakeFood, MakeRecipe, member_request
from apps.catalog.use_cases.update_recipe import UpdateRecipe
from shared.use_case_errrors_mixin import NotFoundError

pytestmark = pytest.mark.django_db


def test_replaces_fields_and_ingredients(
    curated_food: MakeFood, recipe: MakeRecipe
) -> None:
    home = Household.objects.create(name="Home")
    papa, huevo = curated_food("Papa"), curated_food("Huevo")
    tarta = recipe(home, "Tarta", [(papa, 100)], servings=2)
    draft = RecipeDraft(
        "Tarta de papa", 4, "Al horno", [IngredientDraft(huevo.id, 1, Unit.KG)]
    )

    card = UpdateRecipe.perform_or_raise(
        request=member_request(home), recipe_id=tarta.id, draft=draft
    ).result

    tarta.refresh_from_db()
    assert (tarta.name, tarta.search_name, tarta.servings, tarta.notes) == (
        "Tarta de papa",
        "tarta de papa",
        4,
        "Al horno",
    )
    assert [(i.food, i.unit) for i in tarta.ingredients.all()] == [(huevo, "kg")]
    assert card is not None
    assert [i.grams for i in card.ingredients] == [1000]


def test_an_invalid_draft_changes_nothing(
    curated_food: MakeFood, recipe: MakeRecipe
) -> None:
    home = Household.objects.create(name="Home")
    papa = curated_food("Papa")
    tarta = recipe(home, "Tarta", [(papa, 100)])

    [error] = UpdateRecipe.perform(
        request=member_request(home),
        recipe_id=tarta.id,
        draft=RecipeDraft("Tarta", 1, ingredients=[IngredientDraft(0, 1)]),
    ).errors

    assert isinstance(error, ValidationError)
    assert [i.food for i in tarta.ingredients.all()] == [papa]


@pytest.mark.parametrize("deleted", [False, True])
def test_another_households_or_a_deleted_recipe_is_not_found(
    recipe: MakeRecipe, deleted: bool
) -> None:
    home = Household.objects.create(name="Home")
    owner = home if deleted else Household.objects.create(name="Other")
    tarta = recipe(owner, "Tarta", deleted_at=timezone.now() if deleted else None)

    [error] = UpdateRecipe.perform(
        request=member_request(home), recipe_id=tarta.id, draft=RecipeDraft("X", 1)
    ).errors

    assert isinstance(error, NotFoundError)
    tarta.refresh_from_db()
    assert tarta.name == "Tarta"
