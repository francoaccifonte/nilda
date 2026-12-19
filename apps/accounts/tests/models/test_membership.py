import pytest
from django.db import IntegrityError

from apps.accounts.models import Household, Membership, User

pytestmark = pytest.mark.django_db


def test_a_user_can_belong_to_many_households() -> None:
    user = User.objects.create_user("ana@example.com")
    for name in ("Home", "Cabin"):
        household = Household.objects.create(name=name)
        Membership.objects.create(user=user, household=household, role="member")

    assert Membership.objects.filter(user=user).count() == 2


def test_a_user_joins_a_household_only_once() -> None:
    user = User.objects.create_user("ana@example.com")
    household = Household.objects.create(name="Home")
    Membership.objects.create(user=user, household=household, role="owner")

    with pytest.raises(IntegrityError):
        Membership.objects.create(user=user, household=household, role="member")
