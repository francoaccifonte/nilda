import pytest
from django.core.exceptions import ValidationError

from apps.accounts.models import Household
from apps.catalog.domain.quantity import Unit
from apps.catalog.domain.recipe import IngredientDraft, RecipeDraft
from apps.catalog.models import Food, Portion
from apps.catalog.tests.conftest import MakeFood, member_request
from apps.catalog.use_cases.create_recipe import CreateRecipe

pytestmark = pytest.mark.django_db


@pytest.fixture
def home() -> Household:
    return Household.objects.create(name="Home")


def errors(household: Household, ingredients: list[IngredientDraft]) -> list[str]:
    """The ingredient errors of saving a recipe with `ingredients`."""
    use_case = CreateRecipe.perform(
        request=member_request(household),
        draft=RecipeDraft("Tarta", 1, ingredients=ingredients),
    )
    return [
        str(e.messages[0]) for e in use_case.errors if isinstance(e, ValidationError)
    ]


def test_curated_and_own_custom_foods_are_fine(
    home: Household, curated_food: MakeFood
) -> None:
    huevo = curated_food("Huevo")
    large = Portion.objects.create(food=huevo, description="1 large", grams=50)
    alfajor = Food.objects.create(name="Alfajor", source="custom", household=home)

    assert (
        errors(
            home,
            [
                IngredientDraft(huevo.id, 2, Unit.PORTION, large.id),
                IngredientDraft(alfajor.id, 1, Unit.KG),
            ],
        )
        == []
    )


def test_another_households_food_is_unknown(home: Household) -> None:
    other = Household.objects.create(name="Other")
    alfajor = Food.objects.create(name="Alfajor", source="custom", household=other)

    assert errors(home, [IngredientDraft(alfajor.id, 1), IngredientDraft(0, 1)]) == [
        "Unknown food"
    ]


def test_a_portion_of_another_food_is_unknown(
    home: Household, curated_food: MakeFood
) -> None:
    huevo, papa = curated_food("Huevo"), curated_food("Papa")
    large = Portion.objects.create(food=huevo, description="1 large", grams=50)

    assert errors(
        home,
        [
            IngredientDraft(papa.id, 1, Unit.PORTION, large.id),
            IngredientDraft(papa.id, 1, Unit.PORTION, 0),
        ],
    ) == ["Unknown portion"]


def test_an_amount_weighing_more_than_floats_hold_is_rejected(
    home: Household, curated_food: MakeFood
) -> None:
    papa = curated_food("Papa")

    assert errors(home, [IngredientDraft(papa.id, 1e306, Unit.KG)]) == [
        "Amount must be a finite number"
    ]
