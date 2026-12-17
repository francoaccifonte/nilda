from django.core.exceptions import ValidationError

from apps.accounts.domain.time_zones import accepted_time_zones
from apps.accounts.models import Household
from apps.accounts.public.households import members
from apps.accounts.public.tenancy import HouseholdRequest
from apps.accounts.use_cases.household_detail import HouseholdWithMembers
from shared.use_case import UseCase


class UpdateHousehold(UseCase[HouseholdWithMembers]):
    """Any member may change the active household."""

    def __init__(
        self,
        *,
        request: HouseholdRequest,
        household_id: int,
        name: str | None = None,
        time_zone: str | None = None,
    ) -> None:
        super().__init__()
        self.request = request
        self.household_id = household_id
        self.name = name
        self.time_zone = time_zone

    def validate(self) -> None:
        household = self.request.household
        if household is None or household.id != self.household_id:
            return self.add_not_found_error("Not Found")

        if self.time_zone is not None and self.time_zone not in accepted_time_zones():
            self.add_error(ValidationError("Unknown time zone"))

    def _perform(self) -> None:
        household = self.request.household
        assert household is not None
        row = Household.objects.get(id=household.id)
        if self.name is not None:
            row.name = self.name
        if self.time_zone is not None:
            row.time_zone = self.time_zone
        row.save(update_fields=["name", "time_zone"])
        self.result = HouseholdWithMembers(
            row.id, row.name, row.time_zone, members(household)
        )
