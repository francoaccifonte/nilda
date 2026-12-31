from zoneinfo import ZoneInfo

from django.utils import timezone

from apps.accounts.public.meal_types import MealType
from apps.accounts.public.plan_defaults import plan_defaults
from apps.accounts.public.tenancy import HouseholdRequest
from apps.planning.domain.window import Window, current_window, empty_slots
from apps.planning.models import PlannedMeal
from shared.use_case import UseCase


class CurrentWindow(UseCase[Window]):
    """The household's current window, by its plan defaults and time zone."""

    def __init__(self, *, request: HouseholdRequest) -> None:
        super().__init__()
        self.request = request

    def validate(self) -> None:
        if self.request.household is None:
            self.add_forbidden_error("Choose a household first")

    def _perform(self) -> None:
        household = self.request.household
        assert household is not None
        defaults = plan_defaults(household)
        today = timezone.now().astimezone(ZoneInfo(household.time_zone)).date()
        start, end = current_window(today, defaults.start_weekday, defaults.length_days)
        filled = {
            (day, MealType(meal_type))
            for day, meal_type in PlannedMeal.objects.for_household(household)
            .filter(date__range=(start, end))
            .values_list("date", "meal_type")
        }
        empty = empty_slots(start, end, defaults.meal_types, filled)
        self.result = Window(start, end, defaults.meal_types, empty)
