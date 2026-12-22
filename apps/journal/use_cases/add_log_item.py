from datetime import date, time

from django.core.exceptions import ValidationError

from apps.accounts.public.meal_types import MealType
from apps.accounts.public.tenancy import HouseholdRequest
from apps.catalog.public.foods import nutrients_of
from apps.journal.domain.amount import amount_error
from apps.journal.domain.day import Day
from apps.journal.models import LogItem
from apps.journal.use_cases.day_log import DayLog
from shared.use_case import UseCase


class AddLogItem(UseCase[Day]):
    """Logs `amount` grams of a food; the result is the whole day."""

    def __init__(
        self,
        *,
        request: HouseholdRequest,
        day: date,
        meal_type: MealType,
        food_id: int,
        amount: float,
        ate_at: time | None = None,
    ) -> None:
        super().__init__()
        self.request = request
        self.day = day
        self.meal_type = meal_type
        self.food_id = food_id
        self.amount = amount
        self.ate_at = ate_at

    def validate(self) -> None:
        household = self.request.household
        if household is None:
            return self.add_forbidden_error("Choose a household first")
        if error := amount_error(self.amount):
            self.add_error(ValidationError(error))
        if not nutrients_of(household, [self.food_id]):
            self.add_error(ValidationError("Unknown food"))

    def _perform(self) -> None:
        household = self.request.household
        assert household is not None and self.request.user.is_authenticated
        LogItem.objects.create(
            user_id=self.request.user.id,
            household_id=household.id,
            date=self.day,
            meal_type=self.meal_type,
            ate_at=self.ate_at,
            food_id=self.food_id,
            amount=self.amount,
        )
        self.result = self.chain(DayLog, request=self.request, day=self.day).result
