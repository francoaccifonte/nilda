from typing import Annotated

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
from apps.accounts.public.households import household_of, members
from apps.accounts.public.tenancy import HouseholdRequest

router = Router(auth=django_auth)

# Ninja exempts its views from CSRF and only checks it for authenticated operations.
csrf_checked = decorate_view(csrf_protect)


def no_nul(value: str) -> str:
    # Postgres text cannot hold NUL.
    if "\x00" in value:
        raise ValueError("must not contain NUL characters")
    return value


class Credentials(Schema):
    email: Annotated[str, StringConstraints(max_length=254), AfterValidator(no_nul)]
    password: str


class SignUp(Credentials):
    household_name: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=100),
        AfterValidator(no_nul),
    ]


class HouseholdOut(Schema):
    id: int
    name: str


class Me(Schema):
    email: str
    household: HouseholdOut | None


class MemberOut(Schema):
    user_id: int
    email: str
    role: str


class HouseholdDetail(HouseholdOut):
    members: list[MemberOut]


class Message(Schema):
    detail: str


def me_for(user_id: int, email: str) -> Me:
    household = household_of(user_id)
    return Me(
        email=email,
        household=HouseholdOut(id=household.id, name=household.name)
        if household
        else None,
    )


@router.get("/auth/csrf", auth=None, response={204: None})
def csrf(request: HttpRequest) -> Status[None]:
    get_token(request)
    return Status(204, None)


@router.post("/auth/signup", auth=None, response={201: Me, 409: Message})
@csrf_checked
def signup(request: HttpRequest, data: SignUp) -> Status[Me | Message]:
    try:
        services.sign_up(data.email, data.password, data.household_name)
    except services.EmailTaken:
        return Status(409, Message(detail="Email already registered"))
    except ValidationError as error:
        raise HttpError(422, " ".join(error.messages)) from error
    user = services.log_in(request, data.email, data.password)
    assert user is not None
    return Status(201, me_for(user.id, user.email))


@router.post("/auth/login", auth=None, response={200: Me, 401: Message})
@csrf_checked
def login(request: HttpRequest, data: Credentials) -> Status[Me | Message]:
    user = services.log_in(request, data.email, data.password)
    if user is None:
        return Status(401, Message(detail="Invalid email or password"))
    return Status(200, me_for(user.id, user.email))


@router.post("/auth/logout", response={204: None})
def logout(request: HttpRequest) -> Status[None]:
    services.log_out(request)
    return Status(204, None)


@router.get("/auth/me", response=Me)
def me(request: HouseholdRequest) -> Me:
    assert request.user.is_authenticated
    return me_for(request.user.id, request.user.email)


@router.get("/households/{household_id}", response=HouseholdDetail)
def household_detail(request: HouseholdRequest, household_id: int) -> HouseholdDetail:
    household = request.household
    if household is None or household.id != household_id:
        raise HttpError(404, "Not Found")
    return HouseholdDetail(
        id=household.id,
        name=household.name,
        members=[
            MemberOut(user_id=m.user_id, email=m.email, role=m.role)
            for m in members(household)
        ],
    )
