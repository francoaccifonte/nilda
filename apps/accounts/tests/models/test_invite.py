from datetime import timedelta

import pytest
from django.db import IntegrityError
from django.utils import timezone

from apps.accounts.models import Household, Invite, User, invite_token
from apps.accounts.public.dtos import HouseholdDTO

pytestmark = pytest.mark.django_db


def invite(household: Household, **fields: object) -> Invite:
    creator, _ = User.objects.get_or_create(email="ana@example.com")
    return Invite.objects.create(
        household=household,
        created_by=creator,
        expires_at=timezone.now() + timedelta(days=7),
        **fields,
    )


def test_tokens_are_url_safe_and_distinct() -> None:
    first, second = invite_token(), invite_token()

    assert len(first) == 43
    assert first.replace("-", "").replace("_", "").isalnum()
    assert first != second


def test_a_token_is_used_only_once() -> None:
    home = Household.objects.create(name="Home")
    token = invite(home).token

    with pytest.raises(IntegrityError):
        invite(home, token=token)


def test_for_household_excludes_other_households() -> None:
    home = Household.objects.create(name="Home")
    mine = invite(home)
    invite(Household.objects.create(name="Other"))

    rows = Invite.objects.for_household(
        HouseholdDTO(home.id, home.name, home.time_zone)
    )

    assert list(rows) == [mine]


def test_deleting_who_used_it_keeps_the_invite() -> None:
    bob = User.objects.create_user("bob@example.com")
    row = invite(Household.objects.create(name="Home"), used_by=bob)

    bob.delete()
    row.refresh_from_db()

    assert row.used_by is None


def test_is_shown_by_household() -> None:
    assert str(invite(Household.objects.create(name="Home"))) == "invite to Home"
