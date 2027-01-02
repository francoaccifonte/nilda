from datetime import date

from apps.accounts.public.meal_types import MealType
from apps.accounts.public.tenancy import HouseholdRequest
from apps.planning.models import PlannedMeal
from shared.use_case import UseCase


class DeletePlannedMeal(UseCase[None]):
    """Empties the household's slot."""

    def __init__(
        self, *, request: HouseholdRequest, day: date, meal_type: MealType
    ) -> None:
        super().__init__()
        self.request = request
        self.day = day
        self.meal_type = meal_type

    def validate(self) -> None:
        household = self.request.household
        if household is None:
            return self.add_forbidden_error("Choose a household first")
        self.meal = (
            PlannedMeal.objects.for_household(household)
            .filter(date=self.day, meal_type=self.meal_type)
            .first()
        )
        if self.meal is None:
            self.add_not_found_error("Not Found")

    def _perform(self) -> None:
        assert self.meal is not None
        self.meal.delete()
