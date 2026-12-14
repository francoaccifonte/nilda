import pytest

from apps.accounts.models import Household, Membership, User
from apps.accounts.public.dtos import HouseholdDTO, MemberDTO
from apps.accounts.public.households import household_of, members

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

    rows = Membership.objects.for_household(HouseholdDTO(home.id, home.name))

    assert [m.user_id for m in rows] == [ana.id]


def test_household_of_returns_the_users_household() -> None:
    home = Household.objects.create(name="Home")
    ana = join("ana@example.com", home, Membership.Role.OWNER)

    assert household_of(ana.id) == HouseholdDTO(home.id, "Home")


def test_household_of_is_none_without_membership() -> None:
    assert household_of(User.objects.create_user("ana@example.com").id) is None


def test_members_lists_only_that_household() -> None:
    home = Household.objects.create(name="Home")
    ana = join("ana@example.com", home, Membership.Role.OWNER)
    bob = join("bob@example.com", home, Membership.Role.MEMBER)
    join("eve@example.com", Household.objects.create(name="Other"), "owner")

    assert members(HouseholdDTO(home.id, home.name)) == [
        MemberDTO(ana.id, "ana@example.com", "owner"),
        MemberDTO(bob.id, "bob@example.com", "member"),
    ]
