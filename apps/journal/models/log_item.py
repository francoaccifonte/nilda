from typing import ClassVar

from django.db import models
from django.db.models import Q

from apps.accounts.public.dtos import HouseholdDTO
from apps.accounts.public.meal_types import MealType
from apps.accounts.public.tenancy import HouseholdQuerySet
from apps.catalog.public.units import Unit


class LogItemQuerySet(HouseholdQuerySet["LogItem"]):
    def owned_by(
        self, household: HouseholdDTO, user_id: int
    ) -> HouseholdQuerySet[LogItem]:
        """Log lines are private to the user who logged them."""
        return self.for_household(household).filter(user_id=user_id)


class LogItem(models.Model):
    """One food a user ate on a date: `amount` in `unit`s (grams, kilograms or
    portions of the food)."""

    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE)
    household = models.ForeignKey("accounts.Household", on_delete=models.CASCADE)
    date = models.DateField()
    meal_type = models.CharField(
        max_length=10, choices=[(m.value, m.value) for m in MealType]
    )
    ate_at = models.TimeField(null=True)
    food = models.ForeignKey("catalog.Food", on_delete=models.CASCADE)
    amount = models.FloatField()
    unit = models.CharField(
        max_length=10, choices=[(u.value, u.value) for u in Unit], default=Unit.G.value
    )
    portion = models.ForeignKey("catalog.Portion", null=True, on_delete=models.CASCADE)

    objects = LogItemQuerySet.as_manager()

    class Meta:
        indexes: ClassVar = [models.Index(fields=["household", "user", "date"])]
        constraints: ClassVar = [
            # Postgres orders NaN above Infinity, so `< inf` rejects both.
            models.CheckConstraint(
                condition=Q(amount__gt=0, amount__lt=float("inf")),
                name="log_item_amount_is_finite_and_positive",
            ),
            models.CheckConstraint(
                condition=Q(meal_type__in=[m.value for m in MealType]),
                name="log_item_meal_type_is_known",
            ),
            models.CheckConstraint(
                condition=Q(unit__in=[u.value for u in Unit]),
                name="log_item_unit_is_known",
            ),
            models.CheckConstraint(
                condition=Q(unit=Unit.PORTION.value, portion__isnull=False)
                | (~Q(unit=Unit.PORTION.value) & Q(portion=None)),
                name="log_item_portion_iff_portion_unit",
            ),
        ]

    def __str__(self) -> str:
        unit = f"× portion {self.portion_id}" if self.portion_id else self.unit
        return f"{self.amount} {unit} of food {self.food_id} on {self.date}"
