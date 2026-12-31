from datetime import date

from django.core.exceptions import ValidationError

from apps.accounts.public.tenancy import HouseholdRequest
from apps.planning.domain.planned_meal_card import PlannedMealCard
from apps.planning.models import PlannedMeal
from apps.planning.use_cases.planned_meal_cards import cards_of
from shared.use_case import UseCase


class ReadPlannedMeals(UseCase[list[PlannedMealCard]]):
    """The household's meals from `start` to `end`, by date then meal type."""

    def __init__(self, *, request: HouseholdRequest, start: date, end: date) -> None:
        super().__init__()
        self.request = request
        self.start = start
        self.end = end

    def validate(self) -> None:
        if self.request.household is None:
            return self.add_forbidden_error("Choose a household first")
        if self.end < self.start:
            self.add_error(ValidationError("to must be on or after from"))

    def _perform(self) -> None:
        household = self.request.household
        assert household is not None
        meals = (
            PlannedMeal.objects.in_order()
            .for_household(household)
            .filter(date__range=(self.start, self.end))
        )
        self.result = cards_of(household, list(meals))
