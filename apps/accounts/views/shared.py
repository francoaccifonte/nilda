from django.http import HttpRequest

from apps.accounts import services
from apps.accounts.public.dtos import MembershipDTO
from apps.accounts.public.households import memberships_of
from apps.accounts.views.schemas.memberships import MembershipOut
from apps.accounts.views.schemas.users import Me


def me_for(request: HttpRequest) -> Me:
    assert request.user.is_authenticated
    active = services.active_membership(request.user.id, request.session)
    return Me(
        email=request.user.email,
        language=request.user.language,
        household=membership_out(active) if active else None,
        households=[membership_out(m) for m in memberships_of(request.user.id)],
    )


def membership_out(membership: MembershipDTO) -> MembershipOut:
    return MembershipOut(
        id=membership.household.id,
        name=membership.household.name,
        role=membership.role,
    )
