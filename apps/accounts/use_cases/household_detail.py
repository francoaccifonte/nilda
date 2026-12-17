from dataclasses import dataclass

from apps.accounts.public.dtos import MemberDTO
from apps.accounts.public.households import members
from apps.accounts.public.tenancy import HouseholdRequest
from shared.use_case import UseCase


@dataclass(frozen=True)
class HouseholdWithMembers:
    id: int
    name: str
    time_zone: str
    members: list[MemberDTO]


class HouseholdDetail(UseCase[HouseholdWithMembers]):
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
        self.result = HouseholdWithMembers(
            household.id, household.name, household.time_zone, members(household)
        )
