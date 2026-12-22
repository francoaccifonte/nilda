import operator
from collections.abc import Iterable
from functools import reduce
from typing import Any

from django.db import models
from django.db.models import Q

from apps.accounts.public.dtos import HouseholdDTO
from apps.accounts.public.tenancy import HouseholdQuerySet
from apps.catalog.domain.food_label import MAX_NAME_LENGTH
from apps.catalog.domain.nutrients import NUTRIENTS
from apps.catalog.domain.search_text import search_text


class FoodQuerySet(HouseholdQuerySet["Food"]):
    def visible_to(self, household: HouseholdDTO | None) -> FoodQuerySet:
        """Curated foods, plus the household's custom foods."""
        if household is None:
            return self.filter(household=None)
        return self.filter(Q(household=None) | Q(household_id=household.id))


def _all(conditions: Iterable[Q]) -> Q:
    return reduce(operator.and_, conditions)


class Food(models.Model):
    """Nutrients are per 100 g; null means unknown."""

    class Source(models.TextChoices):
        USDA = "usda"
        CUSTOM = "custom"

    name = models.CharField(max_length=MAX_NAME_LENGTH)
    # Unbounded: NFKD can make the name longer.
    search_name = models.TextField(editable=False)
    source = models.CharField(max_length=10, choices=Source)
    usda_id = models.PositiveIntegerField(null=True, unique=True)
    household = models.ForeignKey(
        "accounts.Household", null=True, on_delete=models.CASCADE
    )
    kcal = models.FloatField(null=True)
    protein_g = models.FloatField(null=True)
    carbs_g = models.FloatField(null=True)
    fat_g = models.FloatField(null=True)
    fiber_g = models.FloatField(null=True)
    sugar_g = models.FloatField(null=True)
    sat_fat_g = models.FloatField(null=True)
    sodium_mg = models.FloatField(null=True)

    objects = FoodQuerySet.as_manager()

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(source="usda", usda_id__isnull=False, household=None)
                | Q(source="custom", usda_id=None, household__isnull=False),
                name="food_source_matches_owner",
            ),
            # Postgres orders NaN above Infinity, so `< inf` rejects both.
            models.CheckConstraint(
                condition=_all(
                    Q(**{f"{n}__isnull": True})
                    | Q(**{f"{n}__gte": 0, f"{n}__lt": float("inf")})
                    for n in NUTRIENTS
                ),
                name="food_nutrients_are_finite_and_non_negative",
            ),
        ]

    def __str__(self) -> str:
        return self.name

    def save(self, *args: Any, **kwargs: Any) -> None:
        self.search_name = search_text(self.name)
        super().save(*args, **kwargs)
