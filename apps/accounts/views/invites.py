from django.http import HttpRequest
from ninja import Router, Status
from ninja.security import django_auth

from apps.accounts.models import User
from apps.accounts.public.tenancy import HouseholdRequest
from apps.accounts.use_cases.accept_invite import AcceptInvite
from apps.accounts.use_cases.invite_from_token import InviteFromToken
from apps.accounts.use_cases.log_in import LogIn
from apps.accounts.use_cases.select_household import SelectHousehold
from apps.accounts.use_cases.sign_up_with_invite import SignUpWithInvite
from apps.accounts.views.csrf_checked import csrf_checked
from apps.accounts.views.schemas.invites import InviteOut, InviteSignUp
from apps.accounts.views.schemas.users import Me
from shared.schemas import Message
from shared.use_case_helpers import render_use_case

router = Router(auth=django_auth)


@router.post(
    "/invites/{token}/signup",
    auth=None,
    response={201: Me, 404: Message, 409: Message, 422: Message},
)
@csrf_checked
def invite_signup(
    request: HttpRequest, token: str, data: InviteSignUp
) -> Status[User | None]:
    user = render_use_case(
        SignUpWithInvite,
        email=data.email,
        password=data.password,
        token=token,
        language=data.language,
    )
    render_use_case(LogIn, request, data.email, data.password)
    return Status(201, user)


@router.get("/invites/{token}", auth=None, response={200: InviteOut, 404: Message})
def invite_detail(request: HttpRequest, token: str) -> Status[InviteOut]:
    invite = render_use_case(InviteFromToken, token=token)
    assert invite is not None
    return Status(
        200,
        InviteOut(household_name=invite.household.name, expires_at=invite.expires_at),
    )


@router.post(
    "/invites/{token}/accept",
    response={200: Me, 404: Message, 409: Message},
)
def invite_accept(request: HouseholdRequest, token: str) -> Status[User]:
    assert request.user.is_authenticated
    household_id = render_use_case(AcceptInvite, user=request.user, token=token)
    assert household_id is not None
    render_use_case(SelectHousehold, request=request, household_id=household_id)
    return Status(200, request.user)
