import pytest
from django.contrib.sessions.backends.db import SessionStore
from django.test import RequestFactory
from pydantic import ValidationError

from apps.accounts.models import Household, Membership, User
from apps.accounts.views.schemas.users import Credentials, Me


def test_credentials_accept_an_email_and_password() -> None:
    credentials = Credentials(email="ana@example.com", password="secret")

    assert credentials.email == "ana@example.com"


@pytest.mark.parametrize("email", ["ana\x00@example.com", "a" * 255])
def test_credentials_reject_nul_characters_and_long_emails(email: str) -> None:
    with pytest.raises(ValidationError):
        Credentials(email=email, password="secret")


@pytest.mark.django_db
def test_me_shows_the_active_household_and_all_of_the_users() -> None:
    ana = User.objects.create_user("ana@example.com")
    for name in ["Home", "Cabin"]:
        household = Household.objects.create(name=name)
        Membership.objects.create(user=ana, household=household, role="owner")
    request = RequestFactory().get("/")
    request.session = SessionStore()

    me = Me.from_orm(ana, context={"request": request}).model_dump()

    assert me["email"] == "ana@example.com"
    assert me["household"] is None
    assert [h["name"] for h in me["households"]] == ["Home", "Cabin"]
