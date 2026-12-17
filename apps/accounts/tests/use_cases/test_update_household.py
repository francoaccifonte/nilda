from unittest import mock

import pytest
from django.core.exceptions import ValidationError
from django.db import DatabaseError
from django.test import RequestFactory

from apps.accounts.models import Household
from apps.accounts.public.dtos import HouseholdDTO
from apps.accounts.public.tenancy import HouseholdRequest
from apps.accounts.use_cases.update_household import UpdateHousehold
from shared.use_case_errrors_mixin import NotFoundError

pytestmark = pytest.mark.django_db


def request_in(row: Household | None) -> HouseholdRequest:
    request = HouseholdRequest()
    request.META = RequestFactory().patch("/").META
    request.household = HouseholdDTO(row.id, row.name, row.time_zone) if row else None
    return request


def stored(row: Household) -> tuple[str, str]:
    row.refresh_from_db()
    return row.name, row.time_zone


@pytest.fixture
def home() -> Household:
    return Household.objects.create(name="Home", time_zone="UTC")


def test_name_and_time_zone_are_persisted(home: Household) -> None:
    result = UpdateHousehold.perform(
        request=request_in(home),
        household_id=home.id,
        name="Cabin",
        time_zone="Europe/Madrid",
    ).result

    assert result is not None
    assert (result.name, result.time_zone) == ("Cabin", "Europe/Madrid")
    assert stored(home) == ("Cabin", "Europe/Madrid")


def test_fields_left_out_stay(home: Household) -> None:
    UpdateHousehold.perform(request=request_in(home), household_id=home.id)

    assert stored(home) == ("Home", "UTC")


def test_an_unknown_time_zone_changes_nothing(home: Household) -> None:
    use_case = UpdateHousehold.perform(
        request=request_in(home),
        household_id=home.id,
        name="Cabin",
        time_zone="Mars/Olympus",
    )

    [error] = use_case.errors
    assert isinstance(error, ValidationError)
    assert error.messages == ["Unknown time zone"]
    assert stored(home) == ("Home", "UTC")


@pytest.mark.parametrize("has_active", [True, False])
def test_another_household_is_not_found(home: Household, has_active: bool) -> None:
    other = Household.objects.create(name="Other", time_zone="UTC")

    use_case = UpdateHousehold.perform(
        request=request_in(home if has_active else None),
        household_id=other.id,
        name="Mine",
    )

    [error] = use_case.errors
    assert isinstance(error, NotFoundError)
    assert stored(other) == ("Other", "UTC")


def test_errors_while_saving_propagate(home: Household) -> None:
    with mock.patch.object(Household, "save", side_effect=DatabaseError("boom")):
        with pytest.raises(DatabaseError, match="boom"):
            UpdateHousehold.perform(
                request=request_in(home), household_id=home.id, name="Cabin"
            )

    assert stored(home) == ("Home", "UTC")
