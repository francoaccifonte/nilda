import pytest
from django.test import RequestFactory

from apps.accounts.models import Invite, User
from apps.accounts.public.households import memberships_of
from apps.accounts.public.tenancy import HouseholdRequest
from apps.accounts.tests.http_client import PASSWORD
from apps.accounts.use_cases.create_invite import CreateInvite
from apps.accounts.use_cases.sign_up import SignUp


@pytest.fixture
def owner_invite(db: None) -> tuple[User, Invite]:
    """Ana, owner of "Home", and an invite to it."""
    ana = SignUp.perform_or_raise(
        email="ana@example.com", password=PASSWORD, household_name="Home"
    ).result
    assert ana is not None
    [membership] = memberships_of(ana.id)
    request = HouseholdRequest()
    request.META = RequestFactory().post("/").META
    request.user = ana
    request.household = membership.household
    invite = CreateInvite.perform_or_raise(
        request=request, household_id=membership.household.id
    ).result
    assert invite is not None
    return ana, invite
