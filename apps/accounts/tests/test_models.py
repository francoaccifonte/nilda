import pytest
from django.db import IntegrityError

from apps.accounts.models import Household, Membership, User

pytestmark = pytest.mark.django_db


def test_email_is_stored_lowercase() -> None:
    assert User.objects.create_user("Ana@Example.com").email == "ana@example.com"


def test_email_is_unique_regardless_of_case() -> None:
    User.objects.create_user("ana@example.com")

    with pytest.raises(IntegrityError):
        User.objects.create_user("ANA@example.com")


def test_natural_key_ignores_case() -> None:
    user = User.objects.create_user("ana@example.com")

    assert User.objects.get_by_natural_key("Ana@Example.com") == user


def test_language_defaults_to_english() -> None:
    assert User.objects.create_user("ana@example.com").language == "en"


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
