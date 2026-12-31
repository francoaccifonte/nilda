from collections.abc import Sequence
from datetime import date

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q

from apps.accounts.public.meal_types import MealType
from apps.accounts.public.tenancy import HouseholdRequest
from apps.planning.domain.leftovers import LeftoverTarget, Slot, target_errors
from apps.planning.domain.planned_meal_card import PlannedMealCard
from apps.planning.models import PlannedMeal
from apps.planning.use_cases.planned_meal_cards import cards_of
from shared.use_case import UseCase


def _in_slots(slots: Sequence[Slot]) -> Q:
    q = Q(pk__in=[])
    for s in slots:
        q |= Q(date=s.date, meal_type=s.meal_type)
    return q


class SaveLeftovers(UseCase[list[PlannedMealCard]]):
    """Makes `targets` the leftovers of the recipe meal in the household's slot,
    removing the others. Answers the source, then its leftovers in slot order."""

    def __init__(
        self,
        *,
        request: HouseholdRequest,
        day: date,
        meal_type: MealType,
        targets: Sequence[LeftoverTarget],
    ) -> None:
        super().__init__()
        self.request = request
        self.slot = Slot(day, meal_type)
        self.targets = targets

    def validate(self) -> None:
        household = self.request.household
        if household is None:
            return self.add_forbidden_error("Choose a household first")
        meals = PlannedMeal.objects.for_household(household)
        self.source = meals.filter(
            date=self.slot.date, meal_type=self.slot.meal_type
        ).first()
        if self.source is None:
            return self.add_not_found_error("Not Found")
        if self.source.recipe_id is None:
            return self.add_error(
                ValidationError("Only a recipe meal can have leftovers")
            )
        if errors := target_errors(self.slot, self.targets):
            return self.add_error(ValidationError(errors))
        taken = meals.filter(_in_slots([t.slot for t in self.targets])).exclude(
            leftover_of=self.source
        )
        if taken.exists():
            self.add_error(ValidationError("The slot already has a meal"))

    @transaction.atomic
    def _perform(self) -> None:
        household = self.request.household
        assert household is not None and self.source is not None
        slots = [t.slot for t in self.targets]
        leftovers = PlannedMeal.objects.filter(leftover_of=self.source)
        leftovers.exclude(_in_slots(slots)).delete()
        existing = {Slot(m.date, MealType(m.meal_type)): m for m in leftovers}
        for target in self.targets:
            meal = existing.get(target.slot) or PlannedMeal(
                household_id=household.id,
                date=target.slot.date,
                meal_type=target.slot.meal_type,
                people=self.source.people,
                leftover_of=self.source,
            )
            if target.people is not None:
                meal.people = target.people
            meal.save()
        saved = PlannedMeal.objects.in_order().filter(leftover_of=self.source)
        self.result = cards_of(household, [self.source, *saved])
