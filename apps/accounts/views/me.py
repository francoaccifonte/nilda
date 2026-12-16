from ninja import Router
from ninja.security import django_auth

from apps.accounts import services
from apps.accounts.models import User
from apps.accounts.public.tenancy import HouseholdRequest
from apps.accounts.views.schemas.users import Me, MeUpdate

router = Router(auth=django_auth)


@router.get("/auth/me", response=Me)
def me(request: HouseholdRequest) -> User:
    assert request.user.is_authenticated
    return request.user


@router.patch("/auth/me", response=Me)
def update_me(request: HouseholdRequest, data: MeUpdate) -> User:
    assert request.user.is_authenticated
    services.set_language(request.user, data.language)
    return request.user
