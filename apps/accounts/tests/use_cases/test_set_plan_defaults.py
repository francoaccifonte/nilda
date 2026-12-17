from typing import Any

import pytest
from django.core.exceptions import ValidationError
from django.test import RequestFactory

from apps.accounts.models import Household, PlanDefaults
from apps.accounts.public.dtos import HouseholdDTO, PlanDefaultsDTO
from apps.accounts.public.meal_types import MealType
from apps.accounts.public.tenancy import HouseholdRequest
from apps.accounts.use_cases.set_plan_defaults import SetPlanDefaults
from shared.use_case_errrors_mixin import NotFoundError

pytestmark = pytest.mark.django_db

CHOSEN: dict[str, Any] = {
    "start_weekday": 0,
    "length_days": 14,
    "meal_types": [MealType.DINNER],
}


def set_defaults(
    household_id: int | None = None, **changes: Any
) -> tuple[SetPlanDefaults, int]:
    """Runs the use case as a member of a new household."""
    row = Household.objects.create(name="Home")
    request = HouseholdRequest()
    request.META = RequestFactory().post("/").META
    request.household = HouseholdDTO(row.id, row.name, row.time_zone)
    use_case = SetPlanDefaults.perform(
        request=request,
        household_id=row.id if household_id is None else household_id,
        **CHOSEN | changes,
    )
    return use_case, row.id


def test_the_defaults_are_saved_for_the_household() -> None:
    use_case, household_id = set_defaults()

    assert use_case.result == PlanDefaultsDTO(0, 14, [MealType.DINNER])
    assert PlanDefaults.objects.get().household_id == household_id


def test_saving_again_replaces_them() -> None:
    use_case, _ = set_defaults()

    SetPlanDefaults.perform(
        request=use_case.request,
        household_id=use_case.household_id,
        **CHOSEN | {"length_days": 3},
    )

    assert PlanDefaults.objects.get().length_days == 3


def test_invalid_values_are_not_saved() -> None:
    use_case, _ = set_defaults(meal_types=[])

    [error] = use_case.errors
    assert isinstance(error, ValidationError)
    assert error.messages == ["Pick at least one meal type"]
    assert not PlanDefaults.objects.exists()


def test_another_household_is_not_found() -> None:
    use_case, _ = set_defaults(household_id=0)

    [error] = use_case.errors
    assert isinstance(error, NotFoundError)
    assert not PlanDefaults.objects.exists()
