from apps.accounts.models import Membership
from apps.accounts.public.dtos import HouseholdDTO, MemberDTO


def household_of(user_id: int) -> HouseholdDTO | None:
    membership = (
        Membership.objects.select_related("household").filter(user_id=user_id).first()
    )
    if membership is None:
        return None
    return HouseholdDTO(membership.household.id, membership.household.name)


def members(household: HouseholdDTO) -> list[MemberDTO]:
    memberships = (
        Membership.objects.for_household(household)
        .select_related("user")
        .order_by("id")
    )
    return [MemberDTO(m.user_id, m.user.email, m.role) for m in memberships]
