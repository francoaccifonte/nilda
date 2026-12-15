from django.core.exceptions import ValidationError
from django.http import HttpRequest
from django.views.decorators.csrf import csrf_protect
from ninja import Router, Status
from ninja.decorators import decorate_view
from ninja.errors import HttpError
from ninja.security import django_auth

from apps.accounts import services
from apps.accounts.views.schemas.invites import InviteSignUp
from apps.accounts.views.schemas.users import Me
from apps.accounts.views.shared import me_for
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
    response={201: Me, 404: Message, 409: Message},
)
@csrf_checked
def invite_signup(
    request: HttpRequest, token: str, data: InviteSignUp
) -> Status[Me | Message]:
    try:
        render_use_case(
            use_case=SignUpWithInvite,
            kwargs={
                "email": data.email,
                "password": data.password,
                "token": token,
                "language": data.language,
            },
            serializer=Me,
        )
    except services.InviteInvalid:
        return Status(404, INVITE_INVALID)
    except services.EmailTaken:
        return Status(409, EMAIL_TAKEN)
    except ValidationError as error:
        raise HttpError(422, " ".join(error.messages)) from error
    assert services.log_in(request, data.email, data.password) is not None
    return Status(201, me_for(request))
