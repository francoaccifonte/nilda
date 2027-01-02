from datetime import date
from math import isfinite

from django.core.exceptions import ValidationError

from apps.accounts.public.dtos import HouseholdDTO
from apps.accounts.public.households import members
from apps.accounts.public.meal_types import MealType
from apps.accounts.public.tenancy import HouseholdRequest
from apps.catalog.public.foods import nutrients_of
from apps.catalog.public.portions import grams_of
from apps.catalog.public.recipes import is_listed
from apps.planning.domain.meal_content import MealContent, content_errors, people_error
from apps.planning.domain.planned_meal_card import PlannedMealCard
from apps.planning.models import PlannedMeal
from apps.planning.use_cases.planned_meal_cards import cards_of
from shared.use_case import UseCase


class SavePlannedMeal(UseCase[PlannedMealCard]):
    """Puts `content` in the household's slot, replacing what it held.

    `people` left out keeps the slot's; a new meal takes the closest earlier
    meal's, else the household's member count. A leftover stops being one; a
    meal that is no longer a recipe loses its leftovers.
    """

    def __init__(
        self,
        *,
        request: HouseholdRequest,
        day: date,
        meal_type: MealType,
        content: MealContent,
        people: int | None = None,
    ) -> None:
        super().__init__()
        self.request = request
        self.day = day
        self.meal_type = meal_type
        self.content = content
        self.people = people

    def validate(self) -> None:
        household = self.request.household
        if household is None:
            return self.add_forbidden_error("Choose a household first")
        if self.people is not None and (error := people_error(self.people)):
            self.add_error(ValidationError(error))
        if errors := content_errors(self.content):
            return self.add_error(ValidationError(errors))
        if error := self._catalog_error(household):
            self.add_error(ValidationError(error))

    def _catalog_error(self, household: HouseholdDTO) -> str | None:
        """The recipe must be listed, the food visible and the portion its food's."""
        c = self.content
        if c.recipe_id is not None and not is_listed(household, c.recipe_id):
            return "Unknown recipe"
        if c.food_id is None:
            return None
        if not nutrients_of(household, [c.food_id]):
            return "Unknown food"
        assert c.amount is not None and c.unit is not None
        grams = grams_of(c.food_id, c.unit, c.amount, c.portion_id)
        if grams is None:
            return "Unknown portion"
        if not isfinite(grams):
            # A finite amount of kilograms or portions can weigh more than floats hold.
            return "Amount must be a finite number"
        return None

    def _perform(self) -> None:
        household = self.request.household
        assert household is not None
        slot = PlannedMeal.objects.for_household(household).filter(
            date=self.day, meal_type=self.meal_type
        )
        meal = slot.first() or PlannedMeal(
            household_id=household.id, date=self.day, meal_type=self.meal_type
        )
        if self.people is not None:
            meal.people = self.people
        elif meal.pk is None:
            meal.people = self._default_people(household)
        c = self.content
        meal.recipe_id, meal.food_id, meal.note = c.recipe_id, c.food_id, c.note
        meal.amount, meal.unit, meal.portion_id = c.amount, c.unit or "", c.portion_id
        meal.leftover_of = None
        if c.recipe_id is None and meal.pk is not None:
            PlannedMeal.objects.filter(leftover_of=meal).delete()
        meal.save()
        [self.result] = cards_of(household, [meal])

    def _default_people(self, household: HouseholdDTO) -> int:
        earlier = (
            PlannedMeal.objects.in_order()
            .before(household, self.day, self.meal_type)
            .last()
        )
        return earlier.people if earlier else len(members(household))
