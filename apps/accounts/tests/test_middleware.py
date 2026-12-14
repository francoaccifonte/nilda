import pytest
from django.contrib.auth.models import AnonymousUser
from django.http import HttpResponse

from apps.accounts.middleware import HouseholdMiddleware
from apps.accounts.models import Household, Membership, User
from apps.accounts.public.dtos import HouseholdDTO
from apps.accounts.public.tenancy import HouseholdRequest

pytestmark = pytest.mark.django_db


def household_for(user: User | AnonymousUser) -> HouseholdDTO | None:
    request = HouseholdRequest()
    request.user = user
    HouseholdMiddleware(lambda _: HttpResponse())(request)
    return request.household


def test_member_gets_their_household() -> None:
    household = Household.objects.create(name="Home")
    user = User.objects.create_user("ana@example.com")
    Membership.objects.create(user=user, household=household, role="owner")

    assert household_for(user) == HouseholdDTO(household.id, "Home")


def test_anonymous_gets_no_household() -> None:
    assert household_for(AnonymousUser()) is None
