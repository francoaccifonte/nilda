from django.core.exceptions import ValidationError

from apps.accounts.domain.plan_defaults import PlanDefaults
from apps.accounts.models import PlanDefaults as PlanDefaultsRow
from apps.accounts.public.dtos import PlanDefaultsDTO
from apps.accounts.public.meal_types import MealType
from apps.accounts.public.plan_defaults import plan_defaults
from apps.accounts.public.tenancy import HouseholdRequest
from shared.use_case import UseCase


class SetPlanDefaults(UseCase[PlanDefaultsDTO]):
    def __init__(
        self,
        *,
        request: HouseholdRequest,
        household_id: int,
        start_weekday: int,
        length_days: int,
        meal_types: list[MealType],
    ) -> None:
        super().__init__()
        self.request = request
        self.household_id = household_id
        self.start_weekday = start_weekday
        self.length_days = length_days
        self.meal_types = meal_types

    def validate(self) -> None:
        household = self.request.household
        if household is None or household.id != self.household_id:
            return self.add_not_found_error("Not Found")

        try:
            self.defaults = PlanDefaults(
                self.start_weekday, self.length_days, tuple(self.meal_types)
            )
        except ValueError as e:
            self.add_error(ValidationError(str(e)))

    def _perform(self) -> None:
        household = self.request.household
        assert household is not None
        PlanDefaultsRow.objects.for_household(household).update_or_create(
            household_id=household.id,
            defaults={
                "start_weekday": self.defaults.start_weekday,
                "length_days": self.defaults.length_days,
                "meal_types": list(self.defaults.meal_types),
            },
        )
        self.result = plan_defaults(household)
