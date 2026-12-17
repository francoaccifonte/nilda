from apps.accounts.public.dtos import PlanDefaultsDTO
from apps.accounts.public.plan_defaults import plan_defaults
from apps.accounts.public.tenancy import HouseholdRequest
from shared.use_case import UseCase


class PlanDefaultsDetail(UseCase[PlanDefaultsDTO]):
    def __init__(self, *, request: HouseholdRequest, household_id: int) -> None:
        super().__init__()
        self.request = request
        self.household_id = household_id

    def validate(self) -> None:
        household = self.request.household
        if household is None or household.id != self.household_id:
            return self.add_not_found_error("Not Found")

    def _perform(self) -> None:
        household = self.request.household
        assert household is not None
        self.result = plan_defaults(household)
