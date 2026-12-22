from collections.abc import Callable
from datetime import date
from typing import Any

import pytest

from apps.accounts.models import Household, User
from apps.catalog.models import Food
from apps.journal.models import LogItem

DAY = date(2026, 12, 21)

LogLine = Callable[..., LogItem]


@pytest.fixture
def log_line(db: None) -> LogLine:
    """Saves a lunch line of 100 g on `DAY`; fields override the defaults."""

    def make(user: User, household: Household, food: Food, **fields: Any) -> LogItem:
        defaults = {"date": DAY, "meal_type": "lunch", "amount": 100}
        return LogItem.objects.create(
            user=user, household=household, food=food, **defaults | fields
        )

    return make
