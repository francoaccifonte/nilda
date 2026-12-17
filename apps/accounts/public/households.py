from apps.accounts.models import Membership
from apps.accounts.public.dtos import HouseholdDTO, MemberDTO, MembershipDTO


def _dto(membership: Membership) -> MembershipDTO:
    row = membership.household
    household = HouseholdDTO(row.id, row.name, row.time_zone)
    return MembershipDTO(household, membership.role)


def memberships_of(user_id: int) -> list[MembershipDTO]:
    memberships = (
        Membership.objects.select_related("household")
        .filter(user_id=user_id)
        .order_by("id")
    )
    return [_dto(m) for m in memberships]


def membership_of(user_id: int, household_id: int) -> MembershipDTO | None:
    membership = (
        Membership.objects.select_related("household")
        .filter(user_id=user_id, household_id=household_id)
        .first()
    )
    return _dto(membership) if membership else None


def members(household: HouseholdDTO) -> list[MemberDTO]:
    memberships = (
        Membership.objects.for_household(household)
        .select_related("user")
        .order_by("id")
    )
    return [MemberDTO(m.user_id, m.user.email, m.role) for m in memberships]
