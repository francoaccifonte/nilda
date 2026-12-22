from datetime import time

import pytest
from django.core.exceptions import ValidationError

from apps.accounts.models import Household, User
from apps.accounts.public.meal_types import MealType
from apps.catalog.models import Food, Portion
from apps.journal.domain.line_unit import LineUnit
from apps.journal.models import LogItem
from apps.journal.tests.conftest import LogLine, member_request
from apps.journal.use_cases.update_log_item import LogItemChanges, UpdateLogItem
from shared.use_case_errrors_mixin import ForbiddenError, NotFoundError

pytestmark = pytest.mark.django_db


def update(
    user: User, household: Household | None, item: LogItem, changes: LogItemChanges
) -> UpdateLogItem:
    return UpdateLogItem.perform_or_raise(
        request=member_request(user, household), item_id=item.id, changes=changes
    )


def test_changes_the_given_fields_and_returns_the_day(
    log_line: LogLine, ana: User, home: Household, tomate: Food
) -> None:
    item = log_line(ana, home, tomate, ate_at=time(13))
    arroz = Food.objects.create(name="Arroz", source="usda", usda_id=2)

    day = update(
        ana,
        home,
        item,
        {"food_id": arroz.id, "amount": 80, "meal_type": MealType.DINNER},
    ).result

    item.refresh_from_db()
    assert (item.food_id, item.amount, item.meal_type) == (arroz.id, 80, "dinner")
    assert item.ate_at == time(13)
    assert day is not None
    assert [line.food_name for line in day.meals[2].lines] == ["Arroz"]


def test_the_time_eaten_can_be_cleared(
    log_line: LogLine, ana: User, home: Household, tomate: Food
) -> None:
    item = log_line(ana, home, tomate, ate_at=time(13))

    update(ana, home, item, {"ate_at": None})

    item.refresh_from_db()
    assert item.ate_at is None


def test_rejects_an_invalid_amount_or_food(
    log_line: LogLine, ana: User, home: Household, tomate: Food
) -> None:
    item = log_line(ana, home, tomate)

    with pytest.raises(ValidationError, match="Amount must be more than 0"):
        update(ana, home, item, {"amount": -5})
    with pytest.raises(ValidationError, match="Unknown food"):
        update(ana, home, item, {"food_id": 0})

    item.refresh_from_db()
    assert (item.food_id, item.amount) == (tomate.id, 100)


def test_rejects_kilograms_that_weigh_more_than_a_float_holds(
    log_line: LogLine, ana: User, home: Household, tomate: Food
) -> None:
    item = log_line(ana, home, tomate)

    with pytest.raises(ValidationError, match="finite number"):
        update(ana, home, item, {"amount": 1e306, "unit": LineUnit.KG})

    item.refresh_from_db()
    assert (item.amount, item.unit) == (100, "g")


def test_switches_between_grams_and_a_portion(
    log_line: LogLine, ana: User, home: Household, tomate: Food
) -> None:
    item = log_line(ana, home, tomate)
    cherry = Portion.objects.create(food=tomate, description="1 cherry", grams=17)

    update(
        ana,
        home,
        item,
        {"amount": 2, "unit": LineUnit.PORTION, "portion_id": cherry.id},
    )
    item.refresh_from_db()
    assert (item.amount, item.unit, item.portion) == (2, "portion", cherry)

    update(ana, home, item, {"unit": LineUnit.KG, "portion_id": None})
    item.refresh_from_db()
    assert (item.amount, item.unit, item.portion) == (2, "kg", None)


def test_rejects_a_portion_of_another_food(
    log_line: LogLine, ana: User, home: Household, tomate: Food
) -> None:
    cherry = Portion.objects.create(food=tomate, description="1 cherry", grams=17)
    item = log_line(ana, home, tomate, amount=2, unit="portion", portion=cherry)
    arroz = Food.objects.create(name="Arroz", source="usda", usda_id=2)
    cup = Portion.objects.create(food=arroz, description="1 cup", grams=158)

    with pytest.raises(ValidationError, match="Unknown portion"):
        update(ana, home, item, {"portion_id": cup.id})
    # The portion stays the old food's.
    with pytest.raises(ValidationError, match="Unknown portion"):
        update(ana, home, item, {"food_id": arroz.id})
    with pytest.raises(ValidationError, match="only allowed with the portion unit"):
        update(ana, home, item, {"unit": LineUnit.G})

    item.refresh_from_db()
    assert (item.food_id, item.unit, item.portion) == (tomate.id, "portion", cherry)


def test_another_users_line_is_not_found(
    log_line: LogLine, ana: User, home: Household, tomate: Food
) -> None:
    bob = User.objects.create_user("bob@example.com")
    item = log_line(bob, home, tomate)

    with pytest.raises(NotFoundError):
        update(ana, home, item, {"amount": 5})


def test_requires_an_active_household(
    log_line: LogLine, ana: User, home: Household, tomate: Food
) -> None:
    item = log_line(ana, home, tomate)

    with pytest.raises(ForbiddenError):
        update(ana, None, item, {"amount": 5})
