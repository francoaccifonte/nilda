import pytest

from apps.accounts.models import Household, User
from apps.catalog.models import Food
from apps.journal.models import LogItem
from apps.journal.tests.conftest import LogLine, member_request
from apps.journal.use_cases.delete_log_item import DeleteLogItem
from shared.use_case_errrors_mixin import ForbiddenError, NotFoundError

pytestmark = pytest.mark.django_db


def delete(user: User, household: Household | None, item: LogItem) -> DeleteLogItem:
    return DeleteLogItem.perform_or_raise(
        request=member_request(user, household), item_id=item.id
    )


def test_removes_the_line_and_returns_the_day(
    log_line: LogLine, ana: User, home: Household, tomate: Food
) -> None:
    item = log_line(ana, home, tomate)
    kept = log_line(ana, home, tomate)

    day = delete(ana, home, item).result

    assert list(LogItem.objects.all()) == [kept]
    assert day is not None
    assert [line.id for line in day.meals[1].lines] == [kept.id]


def test_another_households_line_is_not_found(
    log_line: LogLine, ana: User, home: Household, tomate: Food
) -> None:
    item = log_line(ana, Household.objects.create(name="Other"), tomate)

    with pytest.raises(NotFoundError):
        delete(ana, home, item)

    assert LogItem.objects.exists()


def test_requires_an_active_household(
    log_line: LogLine, ana: User, home: Household, tomate: Food
) -> None:
    item = log_line(ana, home, tomate)

    with pytest.raises(ForbiddenError):
        delete(ana, None, item)
