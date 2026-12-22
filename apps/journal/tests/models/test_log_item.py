from typing import Any

import pytest
from django.db import IntegrityError, transaction

from apps.accounts.models import Household, User
from apps.accounts.public.dtos import HouseholdDTO
from apps.catalog.models import Food, Portion, Recipe
from apps.journal.models import LogItem
from apps.journal.tests.conftest import LogLine

pytestmark = pytest.mark.django_db


def test_owned_by_reads_the_users_lines_in_the_household(
    log_line: LogLine, ana: User, home: Household, tomate: Food
) -> None:
    bob = User.objects.create_user("bob@example.com")
    other = Household.objects.create(name="Other")
    own = log_line(ana, home, tomate)
    log_line(bob, home, tomate)
    log_line(ana, other, tomate)

    lines = LogItem.objects.owned_by(HouseholdDTO(home.id, "Home", "UTC"), ana.id)

    assert list(lines) == [own]


@pytest.mark.parametrize(
    "fields",
    [
        {"amount": 0},
        {"amount": -1},
        {"amount": float("inf")},
        {"amount": float("nan")},
        {"meal_type": "brunch"},
        {"unit": "cup"},
        {"unit": "portion"},
    ],
)
def test_rejects_unstorable_lines(
    log_line: LogLine,
    ana: User,
    home: Household,
    tomate: Food,
    fields: dict[str, Any],
) -> None:
    with pytest.raises(IntegrityError):
        log_line(ana, home, tomate, **fields)


def test_a_portion_is_set_only_with_the_portion_unit(
    log_line: LogLine, ana: User, home: Household, tomate: Food
) -> None:
    cherry = Portion.objects.create(food=tomate, description="1 cherry", grams=17)

    for unit in ("g", "kg"):
        with transaction.atomic(), pytest.raises(IntegrityError):
            log_line(ana, home, tomate, unit=unit, portion=cherry)
    assert log_line(ana, home, tomate, unit="portion", portion=cherry).portion == cherry


def test_the_time_eaten_is_optional(
    log_line: LogLine, ana: User, home: Household, tomate: Food
) -> None:
    assert log_line(ana, home, tomate).ate_at is None


def test_str_names_amount_food_and_date(
    log_line: LogLine, ana: User, home: Household, tomate: Food
) -> None:
    line = log_line(ana, home, tomate, amount=150)

    assert str(line) == f"150 g of food {tomate.id} on 2026-12-21"


def test_str_names_the_portion(
    log_line: LogLine, ana: User, home: Household, tomate: Food
) -> None:
    cherry = Portion.objects.create(food=tomate, description="1 cherry", grams=17)
    line = log_line(ana, home, tomate, amount=2, unit="portion", portion=cherry)

    assert str(line) == f"2 × portion {cherry.id} of food {tomate.id} on 2026-12-21"


def test_a_recipe_line_is_counted_in_servings(
    ana: User, home: Household, tarta: Recipe
) -> None:
    item = LogItem.objects.create(
        user=ana,
        household=home,
        date="2026-12-21",
        meal_type="lunch",
        recipe=tarta,
        amount=0.5,
        unit="serving",
    )

    assert str(item) == f"0.5 serving of recipe {tarta.id} on 2026-12-21"


@pytest.mark.parametrize(
    ("with_food", "with_recipe", "unit"),
    [
        (True, True, "g"),
        (False, False, "g"),
        (False, True, "g"),
        (True, False, "serving"),
    ],
)
def test_a_line_has_a_food_or_a_recipe_in_servings(
    ana: User,
    home: Household,
    tomate: Food,
    tarta: Recipe,
    with_food: bool,
    with_recipe: bool,
    unit: str,
) -> None:
    with pytest.raises(IntegrityError), transaction.atomic():
        LogItem.objects.create(
            user=ana,
            household=home,
            date="2026-12-21",
            meal_type="lunch",
            food=tomate if with_food else None,
            recipe=tarta if with_recipe else None,
            amount=1,
            unit=unit,
        )
