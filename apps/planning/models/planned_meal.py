from datetime import date
from typing import ClassVar

from django.db import models
from django.db.models import Case, Q, When

from apps.accounts.public.dtos import HouseholdDTO
from apps.accounts.public.meal_types import MealType
from apps.accounts.public.tenancy import HouseholdQuerySet
from apps.catalog.public.units import Unit

MEAL_TYPES = list(MealType)
# Meal types in the order of the day, not alphabetical.
_MEAL_ORDER = Case(*(When(meal_type=m.value, then=i) for i, m in enumerate(MEAL_TYPES)))


class PlannedMealQuerySet(HouseholdQuerySet["PlannedMeal"]):
    def in_order(self) -> PlannedMealQuerySet:
        """By date, then meal type."""
        return self.alias(meal_order=_MEAL_ORDER).order_by("date", "meal_order")

    def before(
        self, household: HouseholdDTO, day: date, meal_type: MealType
    ) -> HouseholdQuerySet[PlannedMeal]:
        """The household's meals in slots before (`day`, `meal_type`)."""
        earlier = MEAL_TYPES[: MEAL_TYPES.index(meal_type)]
        return self.for_household(household).filter(
            Q(date__lt=day) | Q(date=day, meal_type__in=earlier)
        )


class PlannedMeal(models.Model):
    """What the household eats in a slot, for `people`: a recipe (one serving
    each), `amount` `unit`s of a food per person, only a note, or the leftovers
    of an earlier recipe meal (`leftover_of`, whose recipe it eats). Without a
    food, `unit` is blank."""

    household = models.ForeignKey("accounts.Household", on_delete=models.CASCADE)
    date = models.DateField()
    meal_type = models.CharField(
        max_length=10, choices=[(m.value, m.value) for m in MealType]
    )
    people = models.IntegerField()
    recipe = models.ForeignKey("catalog.Recipe", null=True, on_delete=models.CASCADE)
    food = models.ForeignKey("catalog.Food", null=True, on_delete=models.CASCADE)
    amount = models.FloatField(null=True)
    unit = models.CharField(
        max_length=10, blank=True, choices=[(u.value, u.value) for u in Unit]
    )
    portion = models.ForeignKey("catalog.Portion", null=True, on_delete=models.CASCADE)
    note = models.TextField(blank=True, default="")
    leftover_of = models.ForeignKey(
        "self", null=True, on_delete=models.CASCADE, related_name="leftovers"
    )

    objects = PlannedMealQuerySet.as_manager()

    class Meta:
        constraints: ClassVar = [
            models.UniqueConstraint(
                fields=["household", "date", "meal_type"],
                name="planned_meal_one_per_slot",
            ),
            models.CheckConstraint(
                condition=Q(meal_type__in=[m.value for m in MealType]),
                name="planned_meal_meal_type_is_known",
            ),
            models.CheckConstraint(
                condition=Q(people__gte=1), name="planned_meal_people_is_positive"
            ),
            models.CheckConstraint(
                condition=~Q(recipe__isnull=False, food__isnull=False)
                & (
                    Q(recipe__isnull=False)
                    | Q(food__isnull=False)
                    | Q(note__regex=r"\S")
                    | Q(leftover_of__isnull=False)
                ),
                name="planned_meal_recipe_xor_food_or_note",
            ),
            models.CheckConstraint(
                condition=Q(leftover_of=None) | Q(recipe=None, food=None),
                name="planned_meal_leftover_has_no_content",
            ),
            # Postgres orders NaN above Infinity, so `< inf` rejects both.
            models.CheckConstraint(
                condition=Q(
                    food__isnull=False,
                    amount__isnull=False,
                    amount__gt=0,
                    amount__lt=float("inf"),
                    unit__in=[u.value for u in Unit],
                )
                | Q(food=None, amount=None, unit=""),
                name="planned_meal_quantity_iff_food",
            ),
            models.CheckConstraint(
                condition=Q(unit=Unit.PORTION.value, portion__isnull=False)
                | (~Q(unit=Unit.PORTION.value) & Q(portion=None)),
                name="planned_meal_portion_iff_portion_unit",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.meal_type} on {self.date} for {self.people}"
