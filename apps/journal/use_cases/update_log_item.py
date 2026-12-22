from datetime import time
from typing import TypedDict

from django.core.exceptions import ValidationError

from apps.accounts.public.meal_types import MealType
from apps.accounts.public.tenancy import HouseholdRequest
from apps.catalog.public.foods import nutrients_of
from apps.catalog.public.portions import grams_of
from apps.catalog.public.units import Unit
from apps.journal.domain.amount import amount_error
from apps.journal.domain.day import Day
from apps.journal.domain.portion import portion_error
from apps.journal.models import LogItem
from apps.journal.use_cases.day_log import DayLog
from shared.use_case import UseCase


class LogItemChanges(TypedDict, total=False):
    food_id: int
    amount: float
    unit: Unit
    portion_id: int | None
    ate_at: time | None
    meal_type: MealType


class UpdateLogItem(UseCase[Day]):
    """Changes one of the user's lines; the result is the line's whole day."""

    def __init__(
        self, *, request: HouseholdRequest, item_id: int, changes: LogItemChanges
    ) -> None:
        super().__init__()
        self.request = request
        self.item_id = item_id
        self.changes = changes

    def validate(self) -> None:
        household = self.request.household
        if household is None:
            return self.add_forbidden_error("Choose a household first")
        assert self.request.user.is_authenticated
        self.item = (
            LogItem.objects.owned_by(household, self.request.user.id)
            .filter(id=self.item_id)
            .first()
        )
        if self.item is None:
            return self.add_not_found_error("Not Found")
        if "amount" in self.changes and (error := amount_error(self.changes["amount"])):
            self.add_error(ValidationError(error))
        if "food_id" in self.changes and not nutrients_of(
            household, [self.changes["food_id"]]
        ):
            self.add_error(ValidationError("Unknown food"))
        self._validate_quantity()

    def _validate_quantity(self) -> None:
        """The line as changed: its portion must go with its unit and its food."""
        assert self.item is not None
        food_id = self.changes.get("food_id", self.item.food_id)
        unit = Unit(self.changes.get("unit", self.item.unit))
        portion_id = self.changes.get("portion_id", self.item.portion_id)
        amount = self.changes.get("amount", self.item.amount)
        if error := portion_error(unit, portion_id):
            self.add_error(ValidationError(error))
        elif (grams := grams_of(food_id, unit, amount, portion_id)) is None:
            self.add_error(ValidationError("Unknown portion"))
        elif not amount_error(amount) and (error := amount_error(grams)):
            # A finite amount of kilograms or portions can weigh more than floats hold.
            self.add_error(ValidationError(error))

    def _perform(self) -> None:
        assert self.item is not None
        for field, value in self.changes.items():
            setattr(self.item, field, value)
        self.item.save()
        self.result = self.chain(
            DayLog, request=self.request, day=self.item.date
        ).result
