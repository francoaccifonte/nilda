import pytest
from django.utils import timezone

from apps.accounts.models import Household
from apps.accounts.public.meal_types import MealType
from apps.catalog.models import Food, Portion, Recipe
from apps.catalog.public.units import Unit
from apps.planning.domain.planned_meal_card import PlannedMealCard, RecipeRef, Ref
from apps.planning.tests.conftest import DAY, MakeMeal, dto
from apps.planning.use_cases.planned_meal_cards import cards_of

pytestmark = pytest.mark.django_db


def test_names_the_food_and_portion_and_weighs_the_amount(
    meal: MakeMeal, home: Household, pizza: Food, slice_: Portion
) -> None:
    saved = meal(home, food=pizza, amount=2, unit="portion", portion=slice_)

    assert cards_of(dto(home), [saved]) == [
        PlannedMealCard(
            DAY,
            MealType.DINNER,
            2,
            None,
            Ref(pizza.id, "Pizza"),
            2,
            Unit.PORTION,
            Ref(slice_.id, "1 slice"),
            200,
            "Asado",
        )
    ]


def test_a_deleted_recipe_stays_on_its_meal(
    meal: MakeMeal, home: Household, tarta: Recipe
) -> None:
    Recipe.objects.filter(id=tarta.id).update(deleted_at=timezone.now())
    saved = meal(home, recipe=tarta, note="")

    [card] = cards_of(dto(home), [saved])

    assert card.recipe == RecipeRef(tarta.id, "Tarta", deleted=True)
    assert (card.food, card.amount, card.unit, card.grams) == (None, None, None, None)


def test_a_note_only_meal_has_no_recipe_nor_food(
    meal: MakeMeal, home: Household
) -> None:
    [card] = cards_of(dto(home), [meal(home)])

    assert (card.recipe, card.food, card.note) == (None, None, "Asado")
