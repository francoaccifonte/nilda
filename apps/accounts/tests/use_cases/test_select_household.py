import pytest
from django.contrib.sessions.backends.db import SessionStore
from django.http import HttpRequest
from django.test import RequestFactory

from apps.accounts.models import Household, Invite, User
from apps.accounts.use_cases.select_household import SelectHousehold
from shared.use_case_errrors_mixin import NotFoundError

pytestmark = pytest.mark.django_db


def request_from(user: User) -> HttpRequest:
    request = RequestFactory().post("/")
    request.user = user
    request.session = SessionStore()
    return request


def test_selecting_a_household_stores_it_in_the_session(
    owner_invite: tuple[User, Invite],
) -> None:
    ana, invite = owner_invite
    request = request_from(ana)

    use_case = SelectHousehold.perform(
        request=request, household_id=invite.household_id
    )

    assert use_case.is_valid()
    assert request.session["household_id"] == invite.household_id


def test_a_non_member_is_not_found(owner_invite: tuple[User, Invite]) -> None:
    ana, _ = owner_invite
    request = request_from(ana)
    other = Household.objects.create(name="Other")

    use_case = SelectHousehold.perform(request=request, household_id=other.id)

    [error] = use_case.errors
    assert isinstance(error, NotFoundError)
    assert str(error) == "Not Found"
    assert "household_id" not in request.session
