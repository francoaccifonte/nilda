from ninja import Router, Status
from ninja.security import django_auth

from apps.accounts import services
from apps.accounts.models import User
from apps.accounts.public.households import members
from apps.accounts.public.tenancy import HouseholdRequest
from apps.accounts.views.own_household import own_household
from apps.accounts.views.schemas.households import HouseholdDetail, MemberOut
from apps.accounts.views.schemas.invites import InviteCreated
from apps.accounts.views.schemas.users import Me
from shared.schemas import Message

router = Router(auth=django_auth)


@router.get("/households/{household_id}", response=HouseholdDetail)
def household_detail(request: HouseholdRequest, household_id: int) -> HouseholdDetail:
    household = own_household(request, household_id)
    return HouseholdDetail(
        id=household.id,
        name=household.name,
        members=[
            MemberOut(user_id=m.user_id, email=m.email, role=m.role)
            for m in members(household)
        ],
    )


@router.post("/households/{household_id}/select", response={200: Me, 404: Message})
def select(request: HouseholdRequest, household_id: int) -> Status[User | Message]:
    assert request.user.is_authenticated
    try:
        services.select_household(request, household_id)
    except services.NotAMember:
        return Status(404, Message(detail="Not Found"))
    return Status(200, request.user)


@router.post(
    "/households/{household_id}/invites",
    response={201: InviteCreated, 403: Message},
)
def create_invite(
    request: HouseholdRequest, household_id: int
) -> Status[InviteCreated | Message]:
    household = own_household(request, household_id)
    assert request.user.is_authenticated
    try:
        invite = services.create_invite(request.user.id, household)
    except services.NotOwner:
        return Status(403, Message(detail="Only the owner can invite"))
    return Status(201, InviteCreated(token=invite.token, expires_at=invite.expires_at))
