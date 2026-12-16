from django.core.exceptions import ValidationError
from django.http import HttpRequest
from django.views.decorators.csrf import csrf_protect
from ninja import Router, Status
from ninja.decorators import decorate_view
from ninja.errors import HttpError
from ninja.security import django_auth

from apps.accounts import services
from apps.accounts.models import User
from apps.accounts.views.schemas.invites import InviteSignUp
from apps.accounts.views.schemas.users import Me
from apps.accounts.views.use_cases.sign_up_with_invite import SignUpWithInvite
from shared.schemas import Message
from shared.use_case_helpers import render_use_case

router = Router(auth=django_auth)
csrf_checked = decorate_view(csrf_protect)
INVITE_INVALID = Message(detail="This invite link is invalid or has expired")
EMAIL_TAKEN = Message(detail="Email already registered")


@router.post(
    "/invites/{token}/signup",
    auth=None,
    response={200: Me, 404: Message, 409: Message},
)
@csrf_checked
def invite_signup(
    request: HttpRequest, token: str, data: InviteSignUp
) -> Status[User | None] | Status[Message]:
    response = render_use_case(
        SignUpWithInvite,
        email=data.email,
        password=data.password,
        token=token,
        language=data.language,
    )
    if response.status_code == 200:
        assert services.log_in(request, data.email, data.password) is not None
    return response
