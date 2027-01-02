import pytest
from django.utils import timezone

from apps.accounts.models import Household
from apps.accounts.public.meal_types import MealType
from apps.catalog.models import Food, Portion, Recipe
from apps.catalog.public.units import Unit
from apps.planning.domain.leftovers import Slot
from apps.planning.domain.planned_meal_card import PlannedMealCard, RecipeRef, Ref
from apps.planning.models import PlannedMeal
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
            None,
            None,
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
    assert card.cooked_servings is None


def test_a_leftover_shows_its_sources_recipe_and_slot(
    meal: MakeMeal, home: Household, tarta: Recipe
) -> None:
    source = meal(home, recipe=tarta, note="", people=2)
    meal(home, date="2026-12-24", meal_type="lunch", note="", leftover_of=source)
    meal(home, date="2026-12-24", meal_type="dinner", people=3, leftover_of=source)
    leftovers = list(PlannedMeal.objects.in_order().filter(leftover_of=source))

    cooked, lunch, dinner = cards_of(dto(home), [source, *leftovers])

    assert cooked.cooked_servings == 7
    assert lunch.recipe == RecipeRef(tarta.id, "Tarta", deleted=False)
    assert lunch.leftover_of == Slot(DAY, MealType.DINNER)
    assert (lunch.cooked_servings, dinner.people, dinner.note) == (None, 3, "Asado")


def test_a_recipe_meal_without_leftovers_cooks_its_people(
    meal: MakeMeal, home: Household, tarta: Recipe
) -> None:
    [card] = cards_of(dto(home), [meal(home, recipe=tarta, note="", people=2)])

    assert (card.cooked_servings, card.leftover_of) == (2, None)
