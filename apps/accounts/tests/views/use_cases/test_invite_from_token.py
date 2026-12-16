import pytest
from django.utils import timezone

from apps.accounts.models import Invite, User
from apps.accounts.views.use_cases.invite_from_token import InviteFromToken
from shared.use_case_errrors_mixin import NotFoundError

pytestmark = pytest.mark.django_db


def test_a_usable_token_finds_its_invite(owner_invite: tuple[User, Invite]) -> None:
    _, invite = owner_invite

    assert InviteFromToken.perform(token=invite.token).result == invite


@pytest.mark.parametrize("token", ["unknown", "a\x00b"])
def test_an_unknown_token_is_not_found(token: str) -> None:
    [error] = InviteFromToken.perform(token=token).errors

    assert isinstance(error, NotFoundError)


def test_an_expired_invite_is_not_found(owner_invite: tuple[User, Invite]) -> None:
    _, invite = owner_invite
    Invite.objects.update(expires_at=timezone.now())

    [error] = InviteFromToken.perform(token=invite.token).errors

    assert isinstance(error, NotFoundError)
