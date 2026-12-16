from ninja.errors import HttpError

from apps.accounts.public.dtos import HouseholdDTO
from apps.accounts.public.tenancy import HouseholdRequest


def own_household(request: HouseholdRequest, household_id: int) -> HouseholdDTO:
    household = request.household
    if household is None or household.id != household_id:
        raise HttpError(404, "Not Found")
    return household
