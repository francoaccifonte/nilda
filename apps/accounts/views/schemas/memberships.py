from apps.accounts.public.dtos import MembershipDTO
from apps.accounts.views.schemas.households import HouseholdOut


class MembershipOut(HouseholdOut):
    role: str
    time_zone: str

    @staticmethod
    def resolve_id(membership: MembershipDTO) -> int:
        return membership.household.id

    @staticmethod
    def resolve_name(membership: MembershipDTO) -> str:
        return membership.household.name

    @staticmethod
    def resolve_time_zone(membership: MembershipDTO) -> str:
        return membership.household.time_zone
