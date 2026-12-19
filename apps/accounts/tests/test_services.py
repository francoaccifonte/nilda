import pytest

from apps.accounts.models import Household, Membership, User
from apps.accounts.services import SESSION_HOUSEHOLD, active_membership

pytestmark = pytest.mark.django_db


def member_of(user: User, *names: str) -> list[int]:
    ids = []
    for name in names:
        household = Household.objects.create(name=name)
        Membership.objects.create(user=user, household=household, role="owner")
        ids.append(household.id)
    return ids


@pytest.fixture
def ana() -> User:
    return User.objects.create_user("ana@example.com")


def test_the_household_picked_in_the_session_is_active(ana: User) -> None:
    _, cabin = member_of(ana, "Home", "Cabin")

    active = active_membership(ana.id, {SESSION_HOUSEHOLD: cabin})

    assert active is not None and active.household.id == cabin


def test_the_only_household_is_active_without_a_pick(ana: User) -> None:
    [home] = member_of(ana, "Home")

    active = active_membership(ana.id, {})

    assert active is not None and active.household.id == home


def test_no_household_is_active_without_a_pick_among_several(ana: User) -> None:
    member_of(ana, "Home", "Cabin")

    assert active_membership(ana.id, {}) is None


def test_a_pick_of_someone_elses_household_is_ignored(ana: User) -> None:
    member_of(ana, "Home", "Cabin")
    other = Household.objects.create(name="Other")

    assert active_membership(ana.id, {SESSION_HOUSEHOLD: other.id}) is None


def test_a_user_without_households_has_none_active(ana: User) -> None:
    assert active_membership(ana.id, {}) is None
