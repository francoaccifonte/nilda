from apps.accounts.views.schemas.households import HouseholdOut


class MembershipOut(HouseholdOut):
    role: str
