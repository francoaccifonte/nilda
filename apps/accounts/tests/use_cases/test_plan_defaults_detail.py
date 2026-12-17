import pytest
from django.test import RequestFactory

from apps.accounts.models import Household
from apps.accounts.public.dtos import HouseholdDTO
from apps.accounts.public.tenancy import HouseholdRequest
from apps.accounts.use_cases.plan_defaults_detail import PlanDefaultsDetail
from shared.use_case_errrors_mixin import NotFoundError


def request_in(household: HouseholdDTO | None) -> HouseholdRequest:
    request = HouseholdRequest()
    request.META = RequestFactory().get("/").META
    request.household = household
    return request


@pytest.mark.django_db
def test_the_own_household_has_defaults() -> None:
    row = Household.objects.create(name="Home")
    request = request_in(HouseholdDTO(row.id, row.name, row.time_zone))

    result = PlanDefaultsDetail.perform(request=request, household_id=row.id).result

    assert result is not None
    assert result.length_days == 7


@pytest.mark.parametrize("own", [HouseholdDTO(1, "Home", "UTC"), None])
def test_another_household_is_not_found(own: HouseholdDTO | None) -> None:
    use_case = PlanDefaultsDetail.perform(request=request_in(own), household_id=2)

    [error] = use_case.errors
    assert isinstance(error, NotFoundError)
    assert use_case.result is None
