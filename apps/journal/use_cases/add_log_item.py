from datetime import date, time

from django.core.exceptions import ValidationError

from apps.accounts.public.meal_types import MealType
from apps.accounts.public.tenancy import HouseholdRequest
from apps.catalog.public.foods import nutrients_of
from apps.catalog.public.portions import grams_of
from apps.catalog.public.recipes import is_listed
from apps.journal.domain.amount import amount_error
from apps.journal.domain.day import Day
from apps.journal.domain.line_unit import (
    LineUnit,
    default_unit,
    food_unit,
    line_error,
)
from apps.journal.domain.portion import portion_error
from apps.journal.models import LogItem
from apps.journal.use_cases.day_log import DayLog
from shared.use_case import UseCase


class AddLogItem(UseCase[Day]):
    """Logs `amount` `unit`s of a food, or servings of a recipe; the result is the
    whole day. The unit defaults to grams for a food, servings for a recipe."""

    def __init__(
        self,
        *,
        request: HouseholdRequest,
        day: date,
        meal_type: MealType,
        amount: float,
        food_id: int | None = None,
        recipe_id: int | None = None,
        unit: LineUnit | None = None,
        portion_id: int | None = None,
        ate_at: time | None = None,
    ) -> None:
        super().__init__()
        self.request = request
        self.day = day
        self.meal_type = meal_type
        self.food_id = food_id
        self.recipe_id = recipe_id
        self.amount = amount
        self.unit = unit or default_unit(recipe_id)
        self.portion_id = portion_id
        self.ate_at = ate_at

    def validate(self) -> None:
        household = self.request.household
        if household is None:
            return self.add_forbidden_error("Choose a household first")
        if error := amount_error(self.amount):
            self.add_error(ValidationError(error))
        if error := line_error(self.food_id, self.recipe_id, self.unit):
            return self.add_error(ValidationError(error))
        if self.recipe_id is not None:
            if not is_listed(household, self.recipe_id):
                self.add_error(ValidationError("Unknown recipe"))
            if error := portion_error(self.unit, self.portion_id):
                self.add_error(ValidationError(error))
            return
        assert self.food_id is not None
        if not nutrients_of(household, [self.food_id]):
            self.add_error(ValidationError("Unknown food"))
        if error := portion_error(self.unit, self.portion_id):
            self.add_error(ValidationError(error))
        elif (
            grams := grams_of(
                self.food_id, food_unit(self.unit), self.amount, self.portion_id
            )
        ) is None:
            self.add_error(ValidationError("Unknown portion"))
        elif not amount_error(self.amount) and (error := amount_error(grams)):
            # A finite amount of kilograms or portions can weigh more than floats hold.
            self.add_error(ValidationError(error))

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
            recipe_id=self.recipe_id,
            amount=self.amount,
            unit=self.unit,
            portion_id=self.portion_id,
        )
        self.result = self.chain(DayLog, request=self.request, day=self.day).result
