import pytest
from django.test import RequestFactory

from apps.accounts.domain.invites import INVITE_LIFETIME
from apps.accounts.models import Invite, Membership, User
from apps.accounts.public.dtos import HouseholdDTO
from apps.accounts.public.households import memberships_of
from apps.accounts.public.tenancy import HouseholdRequest
from apps.accounts.tests.http_client import PASSWORD
from apps.accounts.use_cases.create_invite import CreateInvite
from shared.use_case_errrors_mixin import ForbiddenError, NotFoundError

pytestmark = pytest.mark.django_db


def request_from(user: User, household: HouseholdDTO | None) -> HouseholdRequest:
    request = HouseholdRequest()
    request.META = RequestFactory().post("/").META
    request.user = user
    request.household = household
    return request


def household_of(user: User) -> HouseholdDTO:
    [membership] = memberships_of(user.id)
    return membership.household


def test_the_owner_creates_an_invite(owner_invite: tuple[User, Invite]) -> None:
    ana, _ = owner_invite
    household = household_of(ana)

    invite = CreateInvite.perform(
        request=request_from(ana, household), household_id=household.id
    ).result

    assert invite is not None
    assert (invite.household_id, invite.created_by_id) == (household.id, ana.id)
    lifetime = invite.expires_at - invite.created_at
    assert abs(lifetime - INVITE_LIFETIME).total_seconds() < 1


def test_a_member_is_forbidden(owner_invite: tuple[User, Invite]) -> None:
    ana, _ = owner_invite
    household = household_of(ana)
    bob = User.objects.create_user("bob@example.com", PASSWORD)
    Membership.objects.create(
        user=bob, household_id=household.id, role=Membership.Role.MEMBER
    )

    use_case = CreateInvite.perform(
        request=request_from(bob, household), household_id=household.id
    )

    [error] = use_case.errors
    assert isinstance(error, ForbiddenError)
    assert str(error) == "Only the owner can invite"
    assert Invite.objects.count() == 1


@pytest.mark.parametrize("has_household", [True, False])
def test_another_household_is_not_found(
    owner_invite: tuple[User, Invite], has_household: bool
) -> None:
    ana, _ = owner_invite
    household = household_of(ana)
    request = request_from(ana, household if has_household else None)

    use_case = CreateInvite.perform(request=request, household_id=household.id + 1)

    [error] = use_case.errors
    assert isinstance(error, NotFoundError)
    assert str(error) == "Not Found"
    assert Invite.objects.count() == 1
