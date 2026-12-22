from typing import Any

import pytest
from django.db import IntegrityError

from apps.accounts.models import Household, User
from apps.accounts.public.dtos import HouseholdDTO
from apps.catalog.models import Food
from apps.journal.models import LogItem
from apps.journal.tests.conftest import LogLine

pytestmark = pytest.mark.django_db


@pytest.fixture
def ana() -> User:
    return User.objects.create_user("ana@example.com")


@pytest.fixture
def home() -> Household:
    return Household.objects.create(name="Home")


@pytest.fixture
def tomate() -> Food:
    return Food.objects.create(name="Tomate", source="usda", usda_id=1)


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


def test_the_time_eaten_is_optional(
    log_line: LogLine, ana: User, home: Household, tomate: Food
) -> None:
    assert log_line(ana, home, tomate).ate_at is None


def test_str_names_amount_food_and_date(
    log_line: LogLine, ana: User, home: Household, tomate: Food
) -> None:
    line = log_line(ana, home, tomate, amount=150)

    assert str(line) == f"150 g of food {tomate.id} on 2026-12-21"
