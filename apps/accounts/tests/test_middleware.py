import pytest
from django.contrib.auth.models import AnonymousUser
from django.contrib.sessions.backends.db import SessionStore
from django.http import HttpResponse

from apps.accounts.domain.time_zones import DEFAULT_TIME_ZONE
from apps.accounts.middleware import HouseholdMiddleware
from apps.accounts.models import Household, Membership, User
from apps.accounts.public.dtos import HouseholdDTO
from apps.accounts.public.tenancy import HouseholdRequest

pytestmark = pytest.mark.django_db


def household_for(
    user: User | AnonymousUser, selected: int | None = None
) -> HouseholdDTO | None:
    request = HouseholdRequest()
    request.user = user
    request.session = SessionStore()
    if selected is not None:
        request.session["household_id"] = selected
    HouseholdMiddleware(lambda _: HttpResponse())(request)
    return request.household


def test_member_gets_their_household() -> None:
    household = Household.objects.create(name="Home")
    user = User.objects.create_user("ana@example.com")
    Membership.objects.create(user=user, household=household, role="owner")

    assert household_for(user) == HouseholdDTO(household.id, "Home", DEFAULT_TIME_ZONE)


def test_anonymous_gets_no_household() -> None:
    assert household_for(AnonymousUser()) is None


def member_of(*names: str) -> tuple[User, list[Household]]:
    user = User.objects.create_user("ana@example.com")
    households = [Household.objects.create(name=name) for name in names]
    for household in households:
        Membership.objects.create(user=user, household=household, role="member")
    return user, households


def test_the_selected_household_wins() -> None:
    user, [_, cabin] = member_of("Home", "Cabin")

    assert household_for(user, cabin.id) == HouseholdDTO(
        cabin.id, "Cabin", DEFAULT_TIME_ZONE
    )


def test_several_households_and_no_selection_gives_none() -> None:
    user, _ = member_of("Home", "Cabin")

    assert household_for(user) is None


def test_a_selection_the_user_does_not_belong_to_is_ignored() -> None:
    user, [home] = member_of("Home")
    other = Household.objects.create(name="Other")

    assert household_for(user, other.id) == HouseholdDTO(
        home.id, "Home", DEFAULT_TIME_ZONE
    )
