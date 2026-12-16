from ninja import Router
from ninja.security import django_auth

from apps.accounts.models import User
from apps.accounts.public.tenancy import HouseholdRequest
from apps.accounts.use_cases.set_language import SetLanguage
from apps.accounts.views.schemas.users import Me, MeUpdate
from shared.use_case_helpers import render_use_case

router = Router(auth=django_auth)


@router.get("/auth/me", response=Me)
def me(request: HouseholdRequest) -> User:
    assert request.user.is_authenticated
    return request.user


@router.patch("/auth/me", response=Me)
def update_me(request: HouseholdRequest, data: MeUpdate) -> User:
    assert request.user.is_authenticated
    render_use_case(SetLanguage, user=request.user, language=data.language)
    return request.user
