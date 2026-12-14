from unittest import mock

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError

from apps.accounts import services
from apps.accounts.models import Household, Membership, User

pytestmark = pytest.mark.django_db

PASSWORD = "correct-horse-battery"


def test_sign_up_creates_a_household_owned_by_the_user() -> None:
    user = services.sign_up("Ana@example.com", PASSWORD, "Home")

    membership = Membership.objects.get()
    assert (membership.user, membership.role) == (user, "owner")
    assert membership.household.name == "Home"
    assert user.check_password(PASSWORD)


@pytest.mark.parametrize(
    ("email", "password"), [("ana@example.com", "123"), ("not-an-email", PASSWORD)]
)
def test_sign_up_rejects_invalid_input(email: str, password: str) -> None:
    with pytest.raises(ValidationError):
        services.sign_up(email, password, "Home")

    assert not User.objects.exists()


def test_sign_up_rejects_a_taken_email_and_leaves_no_household() -> None:
    services.sign_up("ana@example.com", PASSWORD, "Home")

    with pytest.raises(services.EmailTaken):
        services.sign_up("ANA@example.com", PASSWORD, "Second")

    assert Household.objects.count() == 1


def test_sign_up_reraises_other_integrity_errors() -> None:
    with mock.patch.object(Household.objects, "create", side_effect=IntegrityError):
        with pytest.raises(IntegrityError):
            services.sign_up("ana@example.com", PASSWORD, "Home")
