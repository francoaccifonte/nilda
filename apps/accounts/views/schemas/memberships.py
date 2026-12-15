from apps.accounts.views.schemas.household import HouseholdOut


class MembershipOut(HouseholdOut):
    role: str
