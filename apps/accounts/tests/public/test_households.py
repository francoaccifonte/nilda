import pytest

from apps.accounts.domain.time_zones import DEFAULT_TIME_ZONE
from apps.accounts.models import Household, Membership, User
from apps.accounts.public.dtos import HouseholdDTO, MemberDTO, MembershipDTO
from apps.accounts.public.households import (
    members,
    membership_of,
    memberships_of,
)

pytestmark = pytest.mark.django_db


def join(email: str, household: Household, role: str) -> User:
    user = User.objects.create_user(email)
    Membership.objects.create(user=user, household=household, role=role)
    return user


def test_for_household_excludes_other_households() -> None:
    home = Household.objects.create(name="Home")
    other = Household.objects.create(name="Other")
    ana = join("ana@example.com", home, Membership.Role.OWNER)
    join("bob@example.com", other, Membership.Role.OWNER)

    rows = Membership.objects.for_household(
        HouseholdDTO(home.id, home.name, home.time_zone)
    )

    assert [m.user_id for m in rows] == [ana.id]


def test_memberships_of_lists_the_users_households() -> None:
    home = Household.objects.create(name="Home")
    cabin = Household.objects.create(name="Cabin", time_zone="Europe/Madrid")
    ana = join("ana@example.com", home, Membership.Role.OWNER)
    Membership.objects.create(user=ana, household=cabin, role="member")

    assert memberships_of(ana.id) == [
        MembershipDTO(HouseholdDTO(home.id, "Home", DEFAULT_TIME_ZONE), "owner"),
        MembershipDTO(HouseholdDTO(cabin.id, "Cabin", "Europe/Madrid"), "member"),
    ]
    assert membership_of(ana.id, cabin.id) == memberships_of(ana.id)[1]


def test_no_membership_is_found_for_outsiders() -> None:
    home = Household.objects.create(name="Home")
    eve = User.objects.create_user("eve@example.com")

    assert memberships_of(eve.id) == []
    assert membership_of(eve.id, home.id) is None


def test_members_lists_only_that_household() -> None:
    home = Household.objects.create(name="Home")
    ana = join("ana@example.com", home, Membership.Role.OWNER)
    bob = join("bob@example.com", home, Membership.Role.MEMBER)
    join("eve@example.com", Household.objects.create(name="Other"), "owner")

    assert members(HouseholdDTO(home.id, home.name, home.time_zone)) == [
        MemberDTO(ana.id, "ana@example.com", "owner"),
        MemberDTO(bob.id, "bob@example.com", "member"),
    ]
