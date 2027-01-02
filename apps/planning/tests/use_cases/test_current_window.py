from datetime import UTC, date, datetime

import pytest
from django.utils import timezone

from apps.accounts.models import Household, PlanDefaults
from apps.accounts.public.meal_types import MealType
from apps.planning.domain.window import Window
from apps.planning.tests.conftest import MakeMeal, member_request
from apps.planning.use_cases.current_window import CurrentWindow
from shared.use_case_errrors_mixin import ForbiddenError

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def _now(monkeypatch: pytest.MonkeyPatch) -> None:
    # Thursday 01:00 UTC: still Wednesday 2026-12-23 in Buenos Aires.
    now = datetime(2026, 12, 24, 1, tzinfo=UTC)
    monkeypatch.setattr(timezone, "now", lambda: now)


def test_counts_the_empty_default_slots_from_last_sunday(
    meal: MakeMeal, home: Household, other: Household
) -> None:
    meal(home, date="2026-12-20", meal_type="lunch")
    meal(home, date="2026-12-26", meal_type="dinner")
    meal(home, date="2026-12-26", meal_type="snack")
    meal(home, date="2026-12-27", meal_type="lunch")
    meal(other, date="2026-12-21", meal_type="lunch")

    window = CurrentWindow.perform_or_raise(request=member_request(home)).result

    assert window == Window(
        date(2026, 12, 20),
        date(2026, 12, 26),
        [MealType.LUNCH, MealType.DINNER],
        12,
    )


def test_follows_the_households_plan_defaults_and_time_zone(home: Household) -> None:
    home.time_zone = "UTC"
    home.save()
    PlanDefaults.objects.create(
        household=home, start_weekday=3, length_days=3, meal_types=["breakfast"]
    )

    window = CurrentWindow.perform_or_raise(request=member_request(home)).result

    assert window == Window(
        date(2026, 12, 24), date(2026, 12, 26), [MealType.BREAKFAST], 3
    )


def test_needs_a_household() -> None:
    [error] = CurrentWindow.perform(request=member_request(None)).errors

    assert isinstance(error, ForbiddenError)
