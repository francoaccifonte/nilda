from unittest import mock

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError

from apps.accounts.models import Household, Invite, Membership, User
from apps.accounts.public.households import memberships_of
from apps.accounts.tests.http_client import PASSWORD
from apps.accounts.use_cases.sign_up_with_invite import SignUpWithInvite
from shared.use_case_errrors_mixin import ConflictError, NotFoundError

pytestmark = pytest.mark.django_db


def test_signing_up_joins_the_invites_household(
    owner_invite: tuple[User, Invite],
) -> None:
    _, invite = owner_invite

    bob = SignUpWithInvite.perform(
        email="Bob@example.com", password=PASSWORD, token=invite.token, language="es-AR"
    ).result

    assert bob is not None
    assert (bob.email, bob.language) == ("bob@example.com", "es-AR")
    assert [(m.household.name, m.role) for m in memberships_of(bob.id)] == [
        ("Home", "member")
    ]
    assert Household.objects.count() == 1


def test_an_unknown_token_creates_no_user() -> None:
    use_case = SignUpWithInvite.perform(
        email="bob@example.com", password=PASSWORD, token="unknown"
    )

    [error] = use_case.errors
    assert isinstance(error, NotFoundError)
    assert not User.objects.exists()


def test_a_taken_email_conflicts(owner_invite: tuple[User, Invite]) -> None:
    _, invite = owner_invite

    use_case = SignUpWithInvite.perform(
        email="ana@example.com", password=PASSWORD, token=invite.token
    )

    [error] = use_case.errors
    assert isinstance(error, ConflictError)
    invite.refresh_from_db()
    assert invite.used_by is None


@pytest.mark.parametrize(
    ("email", "password"), [("bob@example.com", "123"), ("not-an-email", PASSWORD)]
)
def test_invalid_credentials_are_rejected(
    owner_invite: tuple[User, Invite], email: str, password: str
) -> None:
    _, invite = owner_invite

    use_case = SignUpWithInvite.perform(
        email=email, password=password, token=invite.token
    )

    [error] = use_case.errors
    assert isinstance(error, ValidationError)
    assert User.objects.count() == 1


def test_other_integrity_errors_propagate() -> None:
    with mock.patch.object(User.objects, "create_user", side_effect=IntegrityError):
        with pytest.raises(IntegrityError):
            SignUpWithInvite.perform(
                email="bob@example.com", password=PASSWORD, token="unknown"
            )


def test_unexpected_errors_while_validating_propagate() -> None:
    with mock.patch(
        "apps.accounts.use_cases.sign_up_with_invite.validate_password",
        side_effect=RuntimeError("boom"),
    ):
        with pytest.raises(RuntimeError, match="boom"):
            SignUpWithInvite.perform(
                email="bob@example.com", password=PASSWORD, token="unknown"
            )


def test_unexpected_errors_while_signing_up_propagate(
    owner_invite: tuple[User, Invite],
) -> None:
    _, invite = owner_invite

    with mock.patch.object(
        Membership.objects, "get_or_create", side_effect=RuntimeError("boom")
    ):
        with pytest.raises(RuntimeError, match="boom"):
            SignUpWithInvite.perform(
                email="bob@example.com", password=PASSWORD, token=invite.token
            )

    assert User.objects.count() == 1
