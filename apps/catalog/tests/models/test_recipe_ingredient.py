import pytest
from django.db import IntegrityError

from apps.accounts.models import Household
from apps.catalog.models import Food, Portion, Recipe, RecipeIngredient

pytestmark = pytest.mark.django_db


@pytest.fixture
def huevo() -> Food:
    return Food.objects.create(name="Huevo", source="usda", usda_id=1)


@pytest.fixture
def tarta() -> Recipe:
    home = Household.objects.create(name="Home")
    return Recipe.objects.create(household=home, name="Tarta", servings=2)


def test_weighs_its_amount_in_its_unit(huevo: Food, tarta: Recipe) -> None:
    large = Portion.objects.create(food=huevo, description="1 large", grams=50)
    eggs = RecipeIngredient.objects.create(
        recipe=tarta, food=huevo, amount=3, unit="portion", portion=large
    )
    flour = RecipeIngredient.objects.create(
        recipe=tarta, food=huevo, amount=0.2, unit="kg"
    )

    assert (eggs.grams, flour.grams) == (150, 200)
    assert list(tarta.ingredients.all()) == [eggs, flour]
    assert str(eggs) == f"3 × portion {large.id} of food {huevo.id}"


@pytest.mark.parametrize("amount", [0, -1, float("inf"), float("nan")])
def test_rejects_unstorable_amounts(huevo: Food, tarta: Recipe, amount: float) -> None:
    with pytest.raises(IntegrityError):
        RecipeIngredient.objects.create(
            recipe=tarta, food=huevo, amount=amount, unit="g"
        )


def test_rejects_an_unknown_unit(huevo: Food, tarta: Recipe) -> None:
    with pytest.raises(IntegrityError):
        RecipeIngredient.objects.create(recipe=tarta, food=huevo, amount=1, unit="cup")


def test_a_portion_goes_with_the_portion_unit_only(huevo: Food, tarta: Recipe) -> None:
    large = Portion.objects.create(food=huevo, description="1 large", grams=50)

    with pytest.raises(IntegrityError):
        RecipeIngredient.objects.create(
            recipe=tarta, food=huevo, amount=1, unit="g", portion=large
        )


def test_the_portion_unit_needs_a_portion(huevo: Food, tarta: Recipe) -> None:
    with pytest.raises(IntegrityError):
        RecipeIngredient.objects.create(
            recipe=tarta, food=huevo, amount=1, unit="portion"
        )
