import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.accounts.models import Household, User
from apps.catalog.models import Food, Portion, Recipe
from apps.journal.domain.line_unit import LineUnit
from apps.journal.models import LogItem
from apps.journal.tests.conftest import LogLine, member_request
from apps.journal.use_cases.update_log_item import LogItemChanges, UpdateLogItem

pytestmark = pytest.mark.django_db


def update(
    user: User, household: Household, item: LogItem, changes: LogItemChanges
) -> UpdateLogItem:
    return UpdateLogItem.perform_or_raise(
        request=member_request(user, household), item_id=item.id, changes=changes
    )


def test_a_food_line_becomes_servings_of_a_recipe(
    log_line: LogLine, ana: User, home: Household, tomate: Food, tarta: Recipe
) -> None:
    cherry = Portion.objects.create(food=tomate, description="1 cherry", grams=17)
    item = log_line(ana, home, tomate, unit="portion", portion=cherry, amount=3)

    update(ana, home, item, {"recipe_id": tarta.id, "amount": 2})

    item.refresh_from_db()
    assert (item.food, item.recipe, item.amount, item.unit, item.portion) == (
        None,
        tarta,
        2,
        "serving",
        None,
    )


def test_a_recipe_line_becomes_grams_of_a_food(
    log_line: LogLine, ana: User, home: Household, tomate: Food, tarta: Recipe
) -> None:
    item = log_line(ana, home, None, recipe=tarta, unit="serving", amount=1)

    update(ana, home, item, {"food_id": tomate.id, "amount": 150})

    item.refresh_from_db()
    assert (item.food, item.recipe, item.amount, item.unit) == (
        tomate,
        None,
        150,
        "g",
    )


def test_a_recipe_line_changes_its_servings(
    log_line: LogLine, ana: User, home: Household, tarta: Recipe
) -> None:
    item = log_line(ana, home, None, recipe=tarta, unit="serving", amount=1)

    update(ana, home, item, {"amount": 1.5})

    item.refresh_from_db()
    assert (item.recipe, item.amount, item.unit) == (tarta, 1.5, "serving")


def test_a_recipe_line_keeps_a_deleted_recipe(
    log_line: LogLine, ana: User, home: Household, tarta: Recipe
) -> None:
    item = log_line(ana, home, None, recipe=tarta, unit="serving", amount=1)
    Recipe.objects.filter(id=tarta.id).update(deleted_at=timezone.now())

    update(ana, home, item, {"amount": 2})

    with pytest.raises(ValidationError, match="Unknown recipe"):
        update(ana, home, item, {"recipe_id": tarta.id})


def test_a_recipe_line_rejects_other_units(
    log_line: LogLine, ana: User, home: Household, tarta: Recipe
) -> None:
    item = log_line(ana, home, None, recipe=tarta, unit="serving", amount=1)

    with pytest.raises(ValidationError, match="Recipes are logged in servings"):
        update(ana, home, item, {"unit": LineUnit.KG})

    item.refresh_from_db()
    assert item.unit == "serving"
