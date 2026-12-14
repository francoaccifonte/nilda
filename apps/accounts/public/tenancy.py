from django.db import models
from django.http import HttpRequest

from apps.accounts.public.dtos import HouseholdDTO


class HouseholdQuerySet[M: models.Model](models.QuerySet[M]):
    """Manager for household-owned models: rows are read through `for_household`."""

    def for_household(self, household: HouseholdDTO) -> HouseholdQuerySet[M]:
        return self.filter(household_id=household.id)


class HouseholdRequest(HttpRequest):
    household: HouseholdDTO | None
