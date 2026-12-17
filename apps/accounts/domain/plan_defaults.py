from dataclasses import dataclass

from apps.accounts.domain.meal_types import MealType

MONDAY, SUNDAY = 0, 6
MIN_LENGTH_DAYS, MAX_LENGTH_DAYS = 1, 31


@dataclass(frozen=True)
class PlanDefaults:
    """What a household's new meal plan starts from; weekdays count from Monday."""

    start_weekday: int = SUNDAY
    length_days: int = 7
    meal_types: tuple[MealType, ...] = (MealType.LUNCH, MealType.DINNER)

    def __post_init__(self) -> None:
        if not MONDAY <= self.start_weekday <= SUNDAY:
            raise ValueError("Start weekday must be between 0 and 6")
        if not MIN_LENGTH_DAYS <= self.length_days <= MAX_LENGTH_DAYS:
            raise ValueError("Length must be between 1 and 31 days")
        if not self.meal_types:
            raise ValueError("Pick at least one meal type")
        # Each once, in the order of the day.
        chosen = {MealType(meal_type) for meal_type in self.meal_types}
        ordered = tuple(meal_type for meal_type in MealType if meal_type in chosen)
        object.__setattr__(self, "meal_types", ordered)
