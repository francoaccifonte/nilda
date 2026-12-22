from datetime import time

import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext

from apps.accounts.models import Household, User
from apps.catalog.models import Food, Portion
from apps.catalog.public.dtos import PortionDTO
from apps.journal.domain.day import Day
from apps.journal.domain.line_unit import LineUnit
from apps.journal.domain.macros import Macros
from apps.journal.tests.conftest import DAY, LogLine, member_request
from apps.journal.use_cases.day_log import DayLog
from shared.use_case_errrors_mixin import ForbiddenError

pytestmark = pytest.mark.django_db


def day_log(user: User, household: Household | None) -> Day:
    result = DayLog.perform_or_raise(
        request=member_request(user, household), day=DAY
    ).result
    assert result is not None
    return result


def test_shows_the_users_lines_of_the_day_with_totals(
    log_line: LogLine, ana: User, home: Household, tomate: Food
) -> None:
    line = log_line(ana, home, tomate, amount=200, ate_at=time(13))
    log_line(ana, home, tomate, date=DAY.replace(day=22))

    day = day_log(ana, home)

    [shown] = day.meals[1].lines
    assert (shown.id, shown.food_id, shown.food_name, shown.amount) == (
        line.id,
        tomate.id,
        "Tomate",
        200,
    )
    assert shown.ate_at == time(13)
    assert shown.totals == Macros(36, 2, 8, None, incomplete=True)
    assert day.totals == shown.totals


def test_reads_the_lines_and_their_foods_in_two_queries(
    log_line: LogLine, ana: User, home: Household, tomate: Food
) -> None:
    log_line(ana, home, tomate)
    log_line(ana, home, tomate, meal_type="dinner")

    with CaptureQueriesContext(connection) as queries:
        day_log(ana, home)

    assert len(queries) == 2


def test_leaves_out_other_users_and_households(
    log_line: LogLine, ana: User, home: Household, tomate: Food
) -> None:
    bob = User.objects.create_user("bob@example.com")
    log_line(bob, home, tomate)
    log_line(ana, Household.objects.create(name="Other"), tomate)

    assert day_log(ana, home).meals[1].lines == []


def test_requires_an_active_household(ana: User) -> None:
    with pytest.raises(ForbiddenError, match="Choose a household first"):
        day_log(ana, None)


def test_a_line_shows_what_was_entered_and_totals_its_grams(
    log_line: LogLine, ana: User, home: Household, tomate: Food
) -> None:
    cherry = Portion.objects.create(food=tomate, description="1 cherry", grams=17)
    log_line(ana, home, tomate, amount=0.5, unit="kg")
    log_line(ana, home, tomate, amount=3, unit="portion", portion=cherry)

    kg, cherries = day_log(ana, home).meals[1].lines

    assert (kg.amount, kg.unit, kg.portion, kg.grams) == (0.5, LineUnit.KG, None, 500)
    assert kg.totals.kcal == 90
    assert (cherries.amount, cherries.unit, cherries.grams) == (3, LineUnit.PORTION, 51)
    assert cherries.portion == PortionDTO(cherry.id, "1 cherry", 17)
    assert cherries.totals.kcal == pytest.approx(9.18)
