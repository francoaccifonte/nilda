import pytest
from django.utils import timezone

from apps.accounts.models import Household, User
from apps.catalog.models import Food, Recipe
from apps.journal.domain.line_unit import LineUnit
from apps.journal.domain.macros import Macros
from apps.journal.tests.conftest import DAY, LogLine, member_request
from apps.journal.use_cases.day_log import DayLog

pytestmark = pytest.mark.django_db


def test_a_recipe_line_counts_its_share_of_the_recipe(
    log_line: LogLine, ana: User, home: Household, tomate: Food, tarta: Recipe
) -> None:
    log_line(ana, home, None, recipe=tarta, unit="serving", amount=2)
    log_line(ana, home, tomate, amount=100)

    day = DayLog.perform_or_raise(request=member_request(ana, home), day=DAY).result

    assert day is not None
    recipe_line, food_line = day.meals[1].lines
    assert (recipe_line.food_id, recipe_line.food_name, recipe_line.grams) == (
        None,
        None,
        None,
    )
    assert (recipe_line.recipe_name, recipe_line.unit) == ("Tarta", LineUnit.SERVING)
    # 2 of 4 servings of 400 g of tomate.
    assert recipe_line.totals == Macros(36, 2, 8, None, incomplete=True)
    assert food_line.recipe_id is None
    assert day.totals == Macros(54, 3, 12, None, incomplete=True)


def test_a_deleted_recipe_still_counts_on_its_days(
    log_line: LogLine, ana: User, home: Household, tarta: Recipe
) -> None:
    log_line(ana, home, None, recipe=tarta, unit="serving", amount=1)
    Recipe.objects.filter(id=tarta.id).update(deleted_at=timezone.now())

    day = DayLog.perform_or_raise(request=member_request(ana, home), day=DAY).result

    assert day is not None
    [line] = day.meals[1].lines
    assert (line.recipe_name, line.totals.kcal) == ("Tarta", 18)
