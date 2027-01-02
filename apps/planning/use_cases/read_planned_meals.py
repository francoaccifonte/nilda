from dataclasses import asdict, dataclass
from datetime import date

from django.core.exceptions import ValidationError

from apps.accounts.public.dtos import HouseholdDTO
from apps.accounts.public.tenancy import HouseholdRequest
from apps.catalog.public.foods import nutrients_of
from apps.catalog.public.recipes import per_serving_of
from apps.planning.domain.day_summary import (
    UNKNOWN,
    DaySummary,
    Nutrition,
    day_summaries,
    of_food,
    of_serving,
)
from apps.planning.domain.planned_meal_card import PlannedMealCard
from apps.planning.models import PlannedMeal
from apps.planning.use_cases.planned_meal_cards import cards_of
from shared.use_case import UseCase


@dataclass(frozen=True)
class PlannedRange:
    meals: list[PlannedMealCard]
    # One per date of the range.
    days: list[DaySummary]


class ReadPlannedMeals(UseCase[PlannedRange]):
    """The household's meals from `start` to `end`, by date then meal type, and
    what each person eats per day."""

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
        cards = cards_of(household, list(meals))
        nutrition = zip(
            [c.date for c in cards], _nutrition_of(household, cards), strict=True
        )
        days = day_summaries(self.start, self.end, nutrition)
        self.result = PlannedRange(cards, days)


def _nutrition_of(
    household: HouseholdDTO, cards: list[PlannedMealCard]
) -> list[Nutrition]:
    """What one person eats in each meal."""
    recipes = per_serving_of(household, {c.recipe.id for c in cards if c.recipe})
    foods = nutrients_of(household, {c.food.id for c in cards if c.food})
    nutrition = []
    for card in cards:
        if card.recipe:
            serving = recipes[card.recipe.id]
            nutrition.append(of_serving(asdict(serving), serving.incomplete))
        elif card.food and card.grams is not None:
            nutrition.append(of_food(asdict(foods[card.food.id]), card.grams))
        else:
            nutrition.append(UNKNOWN)
    return nutrition
