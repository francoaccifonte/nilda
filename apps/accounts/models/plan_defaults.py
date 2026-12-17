from django.db import models

from apps.accounts.models.household import Household
from apps.accounts.public.tenancy import HouseholdQuerySet


class PlanDefaults(models.Model):
    """No row means the domain defaults."""

    household = models.OneToOneField(Household, on_delete=models.CASCADE)
    start_weekday = models.PositiveSmallIntegerField()
    length_days = models.PositiveSmallIntegerField()
    meal_types = models.JSONField()

    objects = HouseholdQuerySet.as_manager()

    def __str__(self) -> str:
        return f"plan defaults of {self.household}"
