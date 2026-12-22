from datetime import time
from typing import Any

import pytest
from django.core.exceptions import ValidationError

from apps.accounts.models import Household, User
from apps.accounts.public.meal_types import MealType
from apps.catalog.models import Food, Portion
from apps.journal.domain.line_unit import LineUnit
from apps.journal.models import LogItem
from apps.journal.tests.conftest import DAY, member_request
from apps.journal.use_cases.add_log_item import AddLogItem
from shared.use_case_errrors_mixin import ForbiddenError

pytestmark = pytest.mark.django_db


def add(user: User, household: Household | None, **fields: Any) -> AddLogItem:
    defaults: dict[str, Any] = {"meal_type": MealType.SNACK, "amount": 50}
    return AddLogItem.perform_or_raise(
        request=member_request(user, household),
        day=DAY,
        **(defaults | fields),
    )


def test_logs_the_food_and_returns_the_day(
    ana: User, home: Household, tomate: Food
) -> None:
    day = add(ana, home, food_id=tomate.id, ate_at=time(17, 30)).result

    item = LogItem.objects.get()
    assert (item.user_id, item.household_id, item.date) == (ana.id, home.id, DAY)
    assert (item.meal_type, item.amount, item.ate_at) == ("snack", 50, time(17, 30))
    assert (item.unit, item.portion) == ("g", None)
    assert day is not None
    assert [line.id for line in day.meals[3].lines] == [item.id]


@pytest.mark.parametrize(
    ("amount", "message"),
    [(0, "Amount must be more than 0"), (float("nan"), "finite number")],
)
def test_rejects_an_invalid_amount(
    ana: User, home: Household, tomate: Food, amount: float, message: str
) -> None:
    with pytest.raises(ValidationError, match=message):
        add(ana, home, food_id=tomate.id, amount=amount)

    assert not LogItem.objects.exists()


def test_rejects_kilograms_that_weigh_more_than_a_float_holds(
    ana: User, home: Household, tomate: Food
) -> None:
    with pytest.raises(ValidationError, match="finite number"):
        add(ana, home, food_id=tomate.id, amount=1e306, unit=LineUnit.KG)

    assert not LogItem.objects.exists()


def test_rejects_a_food_the_household_cannot_see(ana: User, home: Household) -> None:
    other = Household.objects.create(name="Other")
    theirs = Food.objects.create(name="Theirs", source="custom", household=other)

    for food_id in (theirs.id, 0):
        with pytest.raises(ValidationError, match="Unknown food"):
            add(ana, home, food_id=food_id)


def test_logs_kilograms_and_portions_as_entered(
    ana: User, home: Household, tomate: Food
) -> None:
    cherry = Portion.objects.create(food=tomate, description="1 cherry", grams=17)

    add(ana, home, food_id=tomate.id, amount=0.2, unit=LineUnit.KG)
    day = add(
        ana,
        home,
        food_id=tomate.id,
        amount=3,
        unit=LineUnit.PORTION,
        portion_id=cherry.id,
    ).result

    kg, cherries = LogItem.objects.order_by("id")
    assert (kg.amount, kg.unit, kg.portion) == (0.2, "kg", None)
    assert (cherries.amount, cherries.unit, cherries.portion) == (3, "portion", cherry)
    assert day is not None
    assert [line.grams for line in day.meals[3].lines] == [200, 51]


def test_rejects_a_portion_of_another_food(
    ana: User, home: Household, tomate: Food
) -> None:
    arroz = Food.objects.create(name="Arroz", source="usda", usda_id=2)
    cup = Portion.objects.create(food=arroz, description="1 cup", grams=158)

    for portion_id in (cup.id, 0):
        with pytest.raises(ValidationError, match="Unknown portion"):
            add(
                ana,
                home,
                food_id=tomate.id,
                unit=LineUnit.PORTION,
                portion_id=portion_id,
            )

    assert not LogItem.objects.exists()


@pytest.mark.parametrize(
    ("unit", "portion", "message"),
    [
        (LineUnit.PORTION, False, "Portion is required for the portion unit"),
        (LineUnit.G, True, "Portion is only allowed with the portion unit"),
    ],
)
def test_rejects_a_portion_that_does_not_go_with_the_unit(
    ana: User,
    home: Household,
    tomate: Food,
    unit: LineUnit,
    portion: bool,
    message: str,
) -> None:
    cherry = Portion.objects.create(food=tomate, description="1 cherry", grams=17)
    portion_id = cherry.id if portion else None

    with pytest.raises(ValidationError, match=message):
        add(ana, home, food_id=tomate.id, unit=unit, portion_id=portion_id)


def test_requires_an_active_household(ana: User, tomate: Food) -> None:
    with pytest.raises(ForbiddenError):
        add(ana, None, food_id=tomate.id)
