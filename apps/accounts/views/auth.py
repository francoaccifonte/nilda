from django.core.exceptions import ValidationError
from django.http import HttpRequest
from django.middleware.csrf import get_token
from ninja import Router, Status
from ninja.errors import HttpError
from ninja.security import django_auth

from apps.accounts import services
from apps.accounts.models import User
from apps.accounts.views.csrf_checked import csrf_checked
from apps.accounts.views.schemas.auth import SignUp
from apps.accounts.views.schemas.users import Credentials, Me
from shared.schemas import Message

router = Router(auth=django_auth)


@router.get("/auth/csrf", auth=None, response={204: None})
def csrf(request: HttpRequest) -> Status[None]:
    get_token(request)
    return Status(204, None)


@router.post("/auth/signup", auth=None, response={201: Me, 409: Message})
@csrf_checked
def signup(request: HttpRequest, data: SignUp) -> Status[User | Message]:
    try:
        services.sign_up(data.email, data.password, data.household_name, data.language)
    except services.EmailTaken:
        return Status(409, Message(detail="Email already registered"))
    except ValidationError as error:
        raise HttpError(422, " ".join(error.messages)) from error
    user = services.log_in(request, data.email, data.password)
    assert user is not None
    return Status(201, user)


@router.post("/auth/login", auth=None, response={200: Me, 401: Message})
@csrf_checked
def login(request: HttpRequest, data: Credentials) -> Status[User | Message]:
    user = services.log_in(request, data.email, data.password)
    if user is None:
        return Status(401, Message(detail="Invalid email or password"))
    return Status(200, user)


@router.post("/auth/logout", response={204: None})
def logout(request: HttpRequest) -> Status[None]:
    services.log_out(request)
    return Status(204, None)
