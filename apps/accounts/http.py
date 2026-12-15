from datetime import datetime
from typing import Annotated, Literal

from django.core.exceptions import ValidationError
from django.http import HttpRequest
from django.middleware.csrf import get_token
from django.views.decorators.csrf import csrf_protect
from ninja import Router, Schema, Status
from ninja.decorators import decorate_view
from ninja.errors import HttpError
from ninja.security import django_auth
from pydantic import AfterValidator, StringConstraints

from apps.accounts import services
from apps.accounts.public.dtos import HouseholdDTO, MembershipDTO
from apps.accounts.public.households import members, memberships_of
from apps.accounts.public.tenancy import HouseholdRequest

router = Router(auth=django_auth)

# Ninja exempts its views from CSRF and only checks it for authenticated operations.
csrf_checked = decorate_view(csrf_protect)


def no_nul(value: str) -> str:
    # Postgres text cannot hold NUL.
    if "\x00" in value:
        raise ValueError("must not contain NUL characters")
    return value


Language = Literal["en", "es-AR"]


class Credentials(Schema):
    email: Annotated[str, StringConstraints(max_length=254), AfterValidator(no_nul)]
    password: str


class InviteSignUp(Credentials):
    language: Language = "en"


class SignUp(InviteSignUp):
    household_name: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=100),
        AfterValidator(no_nul),
    ]


class MeUpdate(Schema):
    language: Language


class HouseholdOut(Schema):
    id: int
    name: str


class MembershipOut(HouseholdOut):
    role: str


class Me(Schema):
    email: str
    language: str
    household: MembershipOut | None
    households: list[MembershipOut]


class MemberOut(Schema):
    user_id: int
    email: str
    role: str


class HouseholdDetail(HouseholdOut):
    members: list[MemberOut]


class Message(Schema):
    detail: str


class InviteCreated(Schema):
    token: str
    expires_at: datetime


class InviteOut(Schema):
    household_name: str
    expires_at: datetime


def membership_out(membership: MembershipDTO) -> MembershipOut:
    return MembershipOut(
        id=membership.household.id,
        name=membership.household.name,
        role=membership.role,
    )


def me_for(request: HttpRequest) -> Me:
    assert request.user.is_authenticated
    active = services.active_membership(request.user.id, request.session)
    return Me(
        email=request.user.email,
        language=request.user.language,
        household=membership_out(active) if active else None,
        households=[membership_out(m) for m in memberships_of(request.user.id)],
    )


def own_household(request: HouseholdRequest, household_id: int) -> HouseholdDTO:
    household = request.household
    if household is None or household.id != household_id:
        raise HttpError(404, "Not Found")
    return household


INVITE_INVALID = Message(detail="This invite link is invalid or has expired")
ALREADY_MEMBER = Message(detail="You are already a member of this household")
EMAIL_TAKEN = Message(detail="Email already registered")


@router.get("/auth/csrf", auth=None, response={204: None})
def csrf(request: HttpRequest) -> Status[None]:
    get_token(request)
    return Status(204, None)


@router.post("/auth/signup", auth=None, response={201: Me, 409: Message})
@csrf_checked
def signup(request: HttpRequest, data: SignUp) -> Status[Me | Message]:
    try:
        services.sign_up(data.email, data.password, data.household_name, data.language)
    except services.EmailTaken:
        return Status(409, EMAIL_TAKEN)
    except ValidationError as error:
        raise HttpError(422, " ".join(error.messages)) from error
    assert services.log_in(request, data.email, data.password) is not None
    return Status(201, me_for(request))


@router.post("/auth/login", auth=None, response={200: Me, 401: Message})
@csrf_checked
def login(request: HttpRequest, data: Credentials) -> Status[Me | Message]:
    user = services.log_in(request, data.email, data.password)
    if user is None:
        return Status(401, Message(detail="Invalid email or password"))
    return Status(200, me_for(request))


@router.post("/auth/logout", response={204: None})
def logout(request: HttpRequest) -> Status[None]:
    services.log_out(request)
    return Status(204, None)


@router.get("/auth/me", response=Me)
def me(request: HouseholdRequest) -> Me:
    return me_for(request)


@router.patch("/auth/me", response=Me)
def update_me(request: HouseholdRequest, data: MeUpdate) -> Me:
    assert request.user.is_authenticated
    services.set_language(request.user, data.language)
    return me_for(request)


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
def select(request: HouseholdRequest, household_id: int) -> Status[Me | Message]:
    try:
        services.select_household(request, household_id)
    except services.NotAMember:
        return Status(404, Message(detail="Not Found"))
    return Status(200, me_for(request))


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


@router.get("/invites/{token}", auth=None, response={200: InviteOut, 404: Message})
def invite_detail(request: HttpRequest, token: str) -> Status[InviteOut | Message]:
    try:
        invite = services.invite_for(token)
    except services.InviteInvalid:
        return Status(404, INVITE_INVALID)
    return Status(
        200,
        InviteOut(household_name=invite.household.name, expires_at=invite.expires_at),
    )


# @router.post(
#     "/invites/{token}/signup",
#     auth=None,
#     response={201: Me, 404: Message, 409: Message},
# )
# @csrf_checked
# def invite_signup(
#     request: HttpRequest, token: str, data: InviteSignUp
# ) -> Status[Me | Message]:
#     try:
#         services.sign_up_with_invite(data.email, data.password, token, data.language)
#     except services.InviteInvalid:
#         return Status(404, INVITE_INVALID)
#     except services.EmailTaken:
#         return Status(409, EMAIL_TAKEN)
#     except ValidationError as error:
#         raise HttpError(422, " ".join(error.messages)) from error
#     assert services.log_in(request, data.email, data.password) is not None
#     return Status(201, me_for(request))


@router.post(
    "/invites/{token}/accept",
    response={200: Me, 404: Message, 409: Message},
)
def invite_accept(request: HouseholdRequest, token: str) -> Status[Me | Message]:
    assert request.user.is_authenticated
    try:
        household_id = services.accept_invite(request.user, token)
    except services.InviteInvalid:
        return Status(404, INVITE_INVALID)
    except services.AlreadyMember:
        return Status(409, ALREADY_MEMBER)
    services.select_household(request, household_id)
    return Status(200, me_for(request))
