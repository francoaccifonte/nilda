from typing import Any

import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.accounts.models import Household, User
from apps.accounts.public.meal_types import MealType
from apps.catalog.models import Food, Portion, Recipe
from apps.journal.domain.line_unit import LineUnit
from apps.journal.models import LogItem
from apps.journal.tests.conftest import DAY, member_request
from apps.journal.use_cases.add_log_item import AddLogItem

pytestmark = pytest.mark.django_db


def add(user: User, household: Household, **fields: Any) -> AddLogItem:
    defaults: dict[str, Any] = {"meal_type": MealType.LUNCH, "amount": 1}
    return AddLogItem.perform_or_raise(
        request=member_request(user, household), day=DAY, **(defaults | fields)
    )


def test_logs_servings_of_a_recipe(ana: User, home: Household, tarta: Recipe) -> None:
    day = add(ana, home, recipe_id=tarta.id, amount=0.5).result

    item = LogItem.objects.get()
    assert (item.recipe, item.food, item.amount, item.unit) == (
        tarta,
        None,
        0.5,
        "serving",
    )
    assert day is not None
    [line] = day.meals[1].lines
    assert (line.recipe_id, line.recipe_name, line.totals.kcal) == (
        tarta.id,
        "Tarta",
        9,
    )


def test_a_line_needs_a_food_or_a_recipe(
    ana: User, home: Household, tomate: Food, tarta: Recipe
) -> None:
    with pytest.raises(ValidationError, match="a food or a recipe, not both"):
        add(ana, home, food_id=tomate.id, recipe_id=tarta.id)
    with pytest.raises(ValidationError, match="a food or a recipe, not both"):
        add(ana, home)

    assert not LogItem.objects.exists()


@pytest.mark.parametrize(
    ("recipe", "unit", "message"),
    [
        (True, LineUnit.G, "Recipes are logged in servings"),
        (False, LineUnit.SERVING, "Servings are only for recipes"),
    ],
)
def test_servings_go_with_recipes_only(
    ana: User,
    home: Household,
    tomate: Food,
    tarta: Recipe,
    recipe: bool,
    unit: LineUnit,
    message: str,
) -> None:
    what = {"recipe_id": tarta.id} if recipe else {"food_id": tomate.id}

    with pytest.raises(ValidationError, match=message):
        add(ana, home, unit=unit, **what)


def test_a_recipe_line_takes_no_portion(
    ana: User, home: Household, tomate: Food, tarta: Recipe
) -> None:
    cherry = Portion.objects.create(food=tomate, description="1 cherry", grams=17)

    with pytest.raises(ValidationError, match="only allowed with the portion unit"):
        add(ana, home, recipe_id=tarta.id, portion_id=cherry.id)


def test_a_deleted_or_another_households_recipe_is_unknown(
    ana: User, home: Household, tarta: Recipe
) -> None:
    other = Recipe.objects.create(
        household=Household.objects.create(name="Other"), name="Guiso", servings=1
    )
    Recipe.objects.filter(id=tarta.id).update(deleted_at=timezone.now())

    for recipe_id in (tarta.id, other.id):
        with pytest.raises(ValidationError, match="Unknown recipe"):
            add(ana, home, recipe_id=recipe_id)

    assert not LogItem.objects.exists()
