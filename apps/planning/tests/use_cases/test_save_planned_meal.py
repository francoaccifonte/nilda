from typing import Any

import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.accounts.models import Household, Membership, User
from apps.accounts.public.meal_types import MealType
from apps.catalog.models import Food, Portion, Recipe
from apps.catalog.public.units import Unit
from apps.planning.domain.meal_content import MealContent
from apps.planning.domain.planned_meal_card import RecipeRef
from apps.planning.models import PlannedMeal
from apps.planning.tests.conftest import DAY, MakeMeal, dto, member_request
from apps.planning.use_cases.planned_meal_cards import cards_of
from apps.planning.use_cases.save_planned_meal import SavePlannedMeal
from shared.use_case_errrors_mixin import ForbiddenError

pytestmark = pytest.mark.django_db


def save(
    household: Household | None, content: MealContent, people: int | None = None
) -> Any:
    return SavePlannedMeal.perform(
        request=member_request(household),
        day=DAY,
        meal_type=MealType.DINNER,
        content=content,
        people=people,
    )


def test_plans_a_food_per_person(home: Household, pizza: Food) -> None:
    content = MealContent(
        food_id=pizza.id, amount=300, unit=Unit.G, note="Ana's birthday"
    )

    card = save(home, content, people=3).result

    assert (card.food.name, card.grams, card.people) == ("Pizza", 300, 3)
    assert card.note == "Ana's birthday"


def test_replaces_the_slots_content_and_keeps_its_people(
    meal: MakeMeal, home: Household, tarta: Recipe
) -> None:
    meal(home, people=5)

    card = save(home, MealContent(recipe_id=tarta.id)).result

    assert (card.recipe.name, card.note, card.people) == ("Tarta", "", 5)
    assert PlannedMeal.objects.count() == 1


def test_a_leftover_slot_becomes_a_plain_meal(
    meal: MakeMeal, home: Household, tarta: Recipe
) -> None:
    source = meal(home, date="2026-12-22", recipe=tarta, note="")
    meal(home, leftover_of=source, note="")

    card = save(home, MealContent(note="Out")).result

    assert (card.leftover_of, card.recipe, card.note) == (None, None, "Out")
    assert PlannedMeal.objects.get(note="Out").leftover_of is None


def test_a_source_that_stops_being_a_recipe_loses_its_leftovers(
    meal: MakeMeal, home: Household, tarta: Recipe
) -> None:
    source = meal(home, recipe=tarta, note="")
    meal(home, date="2026-12-24", leftover_of=source, note="")

    save(home, MealContent(note="Out"))

    assert list(PlannedMeal.objects.all()) == [source]


def test_a_sources_new_recipe_carries_to_its_leftovers(
    meal: MakeMeal, home: Household, tarta: Recipe, ensalada: Recipe
) -> None:
    source = meal(home, recipe=tarta, note="", people=2)
    leftover = meal(home, date="2026-12-24", leftover_of=source, note="")

    card = save(home, MealContent(recipe_id=ensalada.id)).result

    assert card.cooked_servings == 4
    [read] = cards_of(dto(home), [leftover])
    assert read.recipe == RecipeRef(ensalada.id, "Ensalada", deleted=False)


def test_people_takes_the_closest_earlier_meals(
    meal: MakeMeal, home: Household, other: Household
) -> None:
    meal(home, date="2026-12-22", meal_type="snack", people=4)
    meal(home, meal_type="breakfast", people=6)
    meal(home, meal_type="snack", people=7)
    meal(other, meal_type="lunch", people=9)

    assert save(home, MealContent(note="Asado")).result.people == 6


def test_without_earlier_meals_people_is_the_member_count(home: Household) -> None:
    for email in ("ana@example.com", "bob@example.com"):
        user = User.objects.create_user(email)
        Membership.objects.create(user=user, household=home, role="member")

    assert save(home, MealContent(note="Asado")).result.people == 2


@pytest.mark.parametrize(
    ("content", "error"),
    [
        (MealContent(), "A meal needs a recipe, a food or a note"),
        (MealContent(recipe_id=0), "Unknown recipe"),
        (MealContent(food_id=0, amount=1, unit=Unit.G), "Unknown food"),
    ],
)
def test_rejects_meals_that_cant_be_planned(
    home: Household, content: MealContent, error: str
) -> None:
    [failure] = save(home, content).errors

    assert isinstance(failure, ValidationError)
    assert failure.messages == [error]
    assert not PlannedMeal.objects.exists()


def test_rejects_another_households_or_a_deleted_recipe(
    home: Household, other: Household
) -> None:
    theirs = Recipe.objects.create(household=other, name="Guiso", servings=2)
    gone = Recipe.objects.create(
        household=home, name="Pizza", servings=2, deleted_at=timezone.now()
    )

    for recipe in (theirs, gone):
        [error] = save(home, MealContent(recipe_id=recipe.id)).errors
        assert error.messages == ["Unknown recipe"]


def test_rejects_another_households_custom_food(
    home: Household, other: Household
) -> None:
    theirs = Food.objects.create(name="Dulce", source="custom", household=other)

    [error] = save(home, MealContent(food_id=theirs.id, amount=1, unit=Unit.G)).errors

    assert error.messages == ["Unknown food"]


def test_rejects_a_portion_of_another_food(
    home: Household, pizza: Food, slice_: Portion
) -> None:
    other_food = Food.objects.create(name="Pan", source="usda", usda_id=2)
    content = MealContent(
        food_id=other_food.id, amount=1, unit=Unit.PORTION, portion_id=slice_.id
    )

    [error] = save(home, content).errors

    assert error.messages == ["Unknown portion"]


def test_rejects_grams_beyond_floats(home: Household, pizza: Food) -> None:
    content = MealContent(food_id=pizza.id, amount=1e308, unit=Unit.KG)

    [error] = save(home, content).errors

    assert error.messages == ["Amount must be a finite number"]


def test_rejects_fewer_than_one_person(home: Household) -> None:
    [error] = save(home, MealContent(note="Asado"), people=0).errors

    assert error.messages == ["People must be at least 1"]


def test_needs_a_household() -> None:
    [error] = save(None, MealContent(note="Asado")).errors

    assert isinstance(error, ForbiddenError)
