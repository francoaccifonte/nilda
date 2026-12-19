import pytest

from apps.accounts.models import Household, Membership, User
from apps.accounts.public.dtos import HouseholdDTO

pytestmark = pytest.mark.django_db


def test_for_household_excludes_other_households() -> None:
    home = Household.objects.create(name="Home")
    other = Household.objects.create(name="Other")
    ana = User.objects.create_user("ana@example.com")
    bob = User.objects.create_user("bob@example.com")
    Membership.objects.create(user=ana, household=home, role=Membership.Role.OWNER)
    Membership.objects.create(user=bob, household=other, role=Membership.Role.OWNER)

    rows = Membership.objects.for_household(
        HouseholdDTO(home.id, home.name, home.time_zone)
    )

    assert [m.user_id for m in rows] == [ana.id]
