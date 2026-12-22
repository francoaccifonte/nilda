from dataclasses import asdict
from datetime import date

from apps.accounts.public.meal_types import MealType
from apps.accounts.public.tenancy import HouseholdRequest
from apps.catalog.public.foods import nutrients_of
from apps.journal.domain.day import Day, Line, day_of
from apps.journal.domain.macros import eaten
from apps.journal.models import LogItem
from shared.use_case import UseCase


class DayLog(UseCase[Day]):
    """What the user logged on `day` in the active household, with totals."""

    def __init__(self, *, request: HouseholdRequest, day: date) -> None:
        super().__init__()
        self.request = request
        self.day = day

    def validate(self) -> None:
        if self.request.household is None:
            self.add_forbidden_error("Choose a household first")

    def _perform(self) -> None:
        household = self.request.household
        assert household is not None and self.request.user.is_authenticated
        items = list(
            LogItem.objects.owned_by(household, self.request.user.id).filter(
                date=self.day
            )
        )
        foods = nutrients_of(household, {item.food_id for item in items})
        lines = [
            Line(
                item.id,
                MealType(item.meal_type),
                item.ate_at,
                item.food_id,
                foods[item.food_id].name,
                item.amount,
                eaten(asdict(foods[item.food_id]), item.amount),
            )
            for item in items
        ]
        self.result = day_of(self.day, lines)
