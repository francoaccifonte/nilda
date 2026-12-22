from dataclasses import dataclass
from datetime import time
from typing import TypedDict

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


class LogItemChanges(TypedDict, total=False):
    food_id: int
    recipe_id: int
    amount: float
    unit: LineUnit
    portion_id: int | None
    ate_at: time | None
    meal_type: MealType


@dataclass(frozen=True)
class _ChangedLine:
    food_id: int | None
    recipe_id: int | None
    unit: LineUnit
    portion_id: int | None
    amount: float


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
        if "recipe_id" in self.changes and not is_listed(
            household, self.changes["recipe_id"]
        ):
            self.add_error(ValidationError("Unknown recipe"))
        self._validate_quantity()

    def _changed(self) -> _ChangedLine:
        """The line as changed. A new food drops the recipe and a new recipe the
        food; switching between them resets what the changes leave out: the unit
        to its default, and no portion."""
        item, changes = self.item, self.changes
        assert item is not None
        food_id = changes.get(
            "food_id", None if "recipe_id" in changes else item.food_id
        )
        recipe_id = changes.get(
            "recipe_id", None if "food_id" in changes else item.recipe_id
        )
        switched = (recipe_id is None) != (item.recipe_id is None)
        unit = changes.get("unit") or (
            default_unit(recipe_id) if switched else LineUnit(item.unit)
        )
        portion_id = changes.get("portion_id", None if switched else item.portion_id)
        amount = changes.get("amount", item.amount)
        return _ChangedLine(food_id, recipe_id, unit, portion_id, amount)

    def _validate_quantity(self) -> None:
        """The line as changed: its portion must go with its unit and its food."""
        line = self._changed()
        if error := line_error(line.food_id, line.recipe_id, line.unit):
            return self.add_error(ValidationError(error))
        if error := portion_error(line.unit, line.portion_id):
            self.add_error(ValidationError(error))
        elif line.food_id is None:
            return
        elif (
            grams := grams_of(
                line.food_id, food_unit(line.unit), line.amount, line.portion_id
            )
        ) is None:
            self.add_error(ValidationError("Unknown portion"))
        elif not amount_error(line.amount) and (error := amount_error(grams)):
            # A finite amount of kilograms or portions can weigh more than floats hold.
            self.add_error(ValidationError(error))

    def _perform(self) -> None:
        assert self.item is not None
        line = self._changed()
        for field, value in self.changes.items():
            setattr(self.item, field, value)
        self.item.food_id = line.food_id
        self.item.recipe_id = line.recipe_id
        self.item.unit = line.unit
        self.item.portion_id = line.portion_id
        self.item.save()
        self.result = self.chain(
            DayLog, request=self.request, day=self.item.date
        ).result
