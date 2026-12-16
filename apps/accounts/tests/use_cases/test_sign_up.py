from unittest import mock

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError

from apps.accounts.models import Household, Membership, User
from apps.accounts.public.households import memberships_of
from apps.accounts.tests.http_client import PASSWORD
from apps.accounts.use_cases.sign_up import SignUp
from shared.use_case_errrors_mixin import ConflictError

pytestmark = pytest.mark.django_db


def sign_up(email: str = "ana@example.com", password: str = PASSWORD) -> SignUp:
    return SignUp.perform(email=email, password=password, household_name="Home")


def test_signing_up_creates_the_owner_of_a_new_household() -> None:
    ana = SignUp.perform(
        email="Ana@example.com",
        password=PASSWORD,
        household_name="Home",
        language="es-AR",
    ).result

    assert ana is not None
    assert (ana.email, ana.language) == ("ana@example.com", "es-AR")
    assert [(m.household.name, m.role) for m in memberships_of(ana.id)] == [
        ("Home", "owner")
    ]


def test_a_taken_email_conflicts() -> None:
    sign_up()

    use_case = sign_up("Ana@example.com")

    [error] = use_case.errors
    assert isinstance(error, ConflictError)
    assert str(error) == "Email already registered"
    assert Household.objects.count() == 1


@pytest.mark.parametrize(
    ("email", "password"), [("ana@example.com", "123"), ("not-an-email", PASSWORD)]
)
def test_invalid_credentials_are_rejected(email: str, password: str) -> None:
    use_case = sign_up(email, password)

    [error] = use_case.errors
    assert isinstance(error, ValidationError)
    assert not User.objects.exists()


def test_other_integrity_errors_propagate() -> None:
    with mock.patch.object(User.objects, "create_user", side_effect=IntegrityError):
        with pytest.raises(IntegrityError):
            sign_up()


def test_a_failure_midway_creates_nothing() -> None:
    with mock.patch.object(
        Membership.objects, "create", side_effect=RuntimeError("boom")
    ):
        with pytest.raises(RuntimeError, match="boom"):
            sign_up()

    assert not User.objects.exists()
    assert not Household.objects.exists()
