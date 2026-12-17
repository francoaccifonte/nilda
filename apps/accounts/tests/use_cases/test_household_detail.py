import pytest
from django.test import RequestFactory

from apps.accounts.models import Invite, User
from apps.accounts.public.dtos import HouseholdDTO
from apps.accounts.public.households import memberships_of
from apps.accounts.public.tenancy import HouseholdRequest
from apps.accounts.use_cases.household_detail import HouseholdDetail
from shared.use_case_errrors_mixin import NotFoundError

pytestmark = pytest.mark.django_db


def request_in(household: HouseholdDTO | None) -> HouseholdRequest:
    request = HouseholdRequest()
    request.META = RequestFactory().get("/").META
    request.household = household
    return request


def test_the_own_household_lists_its_members(
    owner_invite: tuple[User, Invite],
) -> None:
    ana, _ = owner_invite
    [membership] = memberships_of(ana.id)
    household = membership.household

    result = HouseholdDetail.perform(
        request=request_in(household), household_id=household.id
    ).result

    assert result is not None
    assert (result.id, result.name) == (household.id, "Home")
    assert result.time_zone == "America/Argentina/Buenos_Aires"
    assert [(m.email, m.role) for m in result.members] == [("ana@example.com", "owner")]


@pytest.mark.parametrize("own", [HouseholdDTO(1, "Home", "UTC"), None])
def test_another_household_is_not_found(own: HouseholdDTO | None) -> None:
    use_case = HouseholdDetail.perform(request=request_in(own), household_id=2)

    [error] = use_case.errors
    assert isinstance(error, NotFoundError)
    assert str(error) == "Not Found"
    assert use_case.result is None
