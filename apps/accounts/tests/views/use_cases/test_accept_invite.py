import pytest

from apps.accounts import services
from apps.accounts.models import Invite, User
from apps.accounts.public.households import memberships_of
from apps.accounts.tests.http_client import PASSWORD
from apps.accounts.views.use_cases.accept_invite import AcceptInvite
from shared.use_case_errrors_mixin import ConflictError, NotFoundError

pytestmark = pytest.mark.django_db


def test_accepting_joins_the_household_and_uses_the_invite(
    owner_invite: tuple[User, Invite],
) -> None:
    _, invite = owner_invite
    bob = User.objects.create_user("bob@example.com", PASSWORD)

    result = AcceptInvite.perform(user=bob, token=invite.token).result

    assert result == invite.household_id
    assert [(m.household.name, m.role) for m in memberships_of(bob.id)] == [
        ("Home", "member")
    ]
    invite.refresh_from_db()
    assert invite.used_by == bob


def test_a_member_cannot_accept_and_the_invite_stays_unused(
    owner_invite: tuple[User, Invite],
) -> None:
    ana, invite = owner_invite

    [error] = AcceptInvite.perform(user=ana, token=invite.token).errors

    assert isinstance(error, ConflictError)
    invite.refresh_from_db()
    assert invite.used_by is None


def test_an_unknown_token_is_not_found() -> None:
    bob = services.sign_up("bob@example.com", PASSWORD, "Cabin")

    [error] = AcceptInvite.perform(user=bob, token="unknown").errors

    assert isinstance(error, NotFoundError)
