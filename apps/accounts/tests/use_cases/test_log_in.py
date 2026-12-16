from unittest import mock

import pytest
from django.contrib.auth import SESSION_KEY
from django.contrib.auth.models import AnonymousUser
from django.contrib.sessions.backends.db import SessionStore
from django.http import HttpRequest

from apps.accounts.models import Household, Membership, User
from apps.accounts.services import SESSION_HOUSEHOLD
from apps.accounts.tests.http_client import PASSWORD
from apps.accounts.use_cases.log_in import LogIn
from apps.accounts.use_cases.sign_up import SignUp
from shared.use_case_errrors_mixin import UnauthorizedError

pytestmark = pytest.mark.django_db


@pytest.fixture
def request_() -> HttpRequest:
    request = HttpRequest()
    request.session = SessionStore()
    request.user = AnonymousUser()
    return request


@pytest.fixture
def ana() -> User:
    user = SignUp.perform_or_raise(
        email="ana@example.com", password=PASSWORD, household_name="Home"
    ).result
    assert user is not None
    return user


def test_logging_in_picks_the_only_household(request_: HttpRequest, ana: User) -> None:
    user = LogIn.perform(request_, "Ana@example.com", PASSWORD).result

    assert user == ana
    assert request_.session[SESSION_KEY] == str(ana.id)
    assert request_.session[SESSION_HOUSEHOLD] == Household.objects.get().id


def test_logging_in_with_several_households_picks_none(
    request_: HttpRequest, ana: User
) -> None:
    Membership.objects.create(
        user=ana,
        household=Household.objects.create(name="Cabin"),
        role=Membership.Role.MEMBER,
    )

    assert LogIn.perform(request_, ana.email, PASSWORD).result == ana
    assert SESSION_HOUSEHOLD not in request_.session


@pytest.mark.parametrize(
    ("email", "password"),
    [("ana@example.com", "wrong"), ("bob@example.com", PASSWORD)],
)
def test_wrong_credentials_are_unauthorized(
    request_: HttpRequest, ana: User, email: str, password: str
) -> None:
    use_case = LogIn.perform(request_, email, password)

    [error] = use_case.errors
    assert isinstance(error, UnauthorizedError)
    assert str(error) == "Invalid email or password"
    assert use_case.result is None
    assert SESSION_KEY not in request_.session


def test_unexpected_errors_propagate(request_: HttpRequest) -> None:
    with mock.patch(
        "apps.accounts.use_cases.log_in.authenticate",
        side_effect=RuntimeError("boom"),
    ):
        with pytest.raises(RuntimeError, match="boom"):
            LogIn.perform(request_, "ana@example.com", PASSWORD)
