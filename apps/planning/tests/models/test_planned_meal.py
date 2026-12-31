from typing import Any

import pytest
from django.db import IntegrityError, transaction

from apps.accounts.models import Household
from apps.accounts.public.meal_types import MealType
from apps.catalog.models import Food, Portion, Recipe
from apps.planning.models import PlannedMeal
from apps.planning.tests.conftest import DAY, MakeMeal, dto

pytestmark = pytest.mark.django_db


def test_for_household_reads_only_the_households_meals(
    meal: MakeMeal, home: Household, other: Household
) -> None:
    own = meal(home)
    meal(other)

    assert list(PlannedMeal.objects.for_household(dto(home))) == [own]


def test_in_order_sorts_by_date_then_meal_type(meal: MakeMeal, home: Household) -> None:
    snack = meal(home, meal_type="snack")
    breakfast = meal(home, date="2026-12-24", meal_type="breakfast")
    lunch = meal(home, meal_type="lunch")

    assert list(PlannedMeal.objects.in_order()) == [lunch, snack, breakfast]


def test_before_reads_earlier_slots_only(
    meal: MakeMeal, home: Household, other: Household
) -> None:
    yesterday = meal(home, date="2026-12-22", meal_type="snack")
    lunch = meal(home, meal_type="lunch")
    meal(home, meal_type="snack")
    meal(home, date="2026-12-24", meal_type="breakfast")
    meal(other, meal_type="breakfast")

    earlier = PlannedMeal.objects.in_order().before(dto(home), DAY, MealType.DINNER)

    assert list(earlier) == [yesterday, lunch]


def test_one_meal_per_slot(meal: MakeMeal, home: Household, other: Household) -> None:
    meal(home)
    meal(other)

    with pytest.raises(IntegrityError):
        meal(home)


def test_stores_a_recipe_or_a_food_with_its_quantity(
    meal: MakeMeal, home: Household, tarta: Recipe, pizza: Food, slice_: Portion
) -> None:
    meal(home, meal_type="lunch", recipe=tarta, note="")
    meal(home, food=pizza, amount=300, unit="g", note="")
    saved = meal(
        home, meal_type="snack", food=pizza, amount=2, unit="portion", portion=slice_
    )

    assert str(saved) == "snack on 2026-12-23 for 2"


@pytest.mark.parametrize(
    "fields",
    [
        {"meal_type": "brunch"},
        {"people": 0},
        {"note": ""},
        {"note": " \n"},
        {"recipe": True, "food": True, "amount": 1, "unit": "g"},
        {"food": True},
        {"food": True, "amount": 1},
        {"food": True, "amount": 0, "unit": "g"},
        {"food": True, "amount": float("inf"), "unit": "g"},
        {"food": True, "amount": float("nan"), "unit": "g"},
        {"food": True, "amount": 1, "unit": "cup"},
        {"food": True, "amount": 1, "unit": "portion"},
        {"food": True, "amount": 1, "unit": "g", "portion": True},
        {"amount": 1, "unit": "g"},
        {"recipe": True, "unit": "g"},
    ],
)
def test_rejects_unstorable_meals(
    meal: MakeMeal,
    home: Household,
    tarta: Recipe,
    pizza: Food,
    slice_: Portion,
    fields: dict[str, Any],
) -> None:
    refs = {"recipe": tarta, "food": pizza, "portion": slice_}
    values = {k: refs[k] if v is True else v for k, v in fields.items()}

    with pytest.raises(IntegrityError), transaction.atomic():
        meal(home, **values)


def test_a_leftover_needs_no_note_and_goes_with_its_source(
    meal: MakeMeal, home: Household, tarta: Recipe
) -> None:
    source = meal(home, recipe=tarta, note="")
    meal(home, date="2026-12-24", meal_type="lunch", note="", leftover_of=source)

    source.delete()

    assert not PlannedMeal.objects.exists()


@pytest.mark.parametrize(
    "fields",
    [{"recipe": True}, {"food": True, "amount": 1, "unit": "g"}],
)
def test_a_leftover_has_no_recipe_nor_food(
    meal: MakeMeal,
    home: Household,
    tarta: Recipe,
    pizza: Food,
    fields: dict[str, Any],
) -> None:
    source = meal(home, recipe=tarta, note="")
    refs = {"recipe": tarta, "food": pizza}
    values = {k: refs[k] if v is True else v for k, v in fields.items()}

    with pytest.raises(IntegrityError), transaction.atomic():
        meal(home, meal_type="snack", leftover_of=source, **values)
