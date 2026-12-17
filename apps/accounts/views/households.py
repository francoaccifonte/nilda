from ninja import Router, Status
from ninja.security import django_auth

from apps.accounts.models import Invite, User
from apps.accounts.public.tenancy import HouseholdRequest
from apps.accounts.use_cases.create_invite import CreateInvite
from apps.accounts.use_cases.household_detail import (
    HouseholdDetail,
    HouseholdWithMembers,
)
from apps.accounts.use_cases.select_household import SelectHousehold
from apps.accounts.use_cases.update_household import UpdateHousehold
from apps.accounts.views.schemas.household_update import HouseholdUpdate
from apps.accounts.views.schemas.households import (
    HouseholdDetail as HouseholdDetailOut,
)
from apps.accounts.views.schemas.invites import InviteCreated
from apps.accounts.views.schemas.users import Me
from shared.schemas import Message
from shared.use_case_helpers import render_use_case

router = Router(auth=django_auth)


@router.get(
    "/households/{household_id}",
    response={200: HouseholdDetailOut, 404: Message},
)
def household_detail(
    request: HouseholdRequest, household_id: int
) -> Status[HouseholdWithMembers | None]:
    household = render_use_case(
        HouseholdDetail, request=request, household_id=household_id
    )
    return Status(200, household)


@router.patch(
    "/households/{household_id}",
    response={200: HouseholdDetailOut, 404: Message, 422: Message},
)
def update_household(
    request: HouseholdRequest, household_id: int, data: HouseholdUpdate
) -> Status[HouseholdWithMembers | None]:
    household = render_use_case(
        UpdateHousehold,
        request=request,
        household_id=household_id,
        name=data.name,
        time_zone=data.time_zone,
    )
    return Status(200, household)


@router.post("/households/{household_id}/select", response={200: Me, 404: Message})
def select(request: HouseholdRequest, household_id: int) -> Status[User]:
    assert request.user.is_authenticated
    render_use_case(SelectHousehold, request=request, household_id=household_id)
    return Status(200, request.user)


@router.post(
    "/households/{household_id}/invites",
    response={201: InviteCreated, 403: Message, 404: Message},
)
def create_invite(
    request: HouseholdRequest, household_id: int
) -> Status[Invite | None]:
    invite = render_use_case(CreateInvite, request=request, household_id=household_id)
    return Status(201, invite)
