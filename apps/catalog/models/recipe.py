from functools import cached_property
from typing import Any

from django.db import models
from django.db.models import Q

from apps.accounts.public.dtos import HouseholdDTO
from apps.accounts.public.tenancy import HouseholdQuerySet
from apps.catalog.domain.food_label import MAX_NAME_LENGTH
from apps.catalog.domain.nutrients import NUTRIENTS
from apps.catalog.domain.recipe_nutrition import Nutrition, nutrition_of
from apps.catalog.domain.search_text import search_text


class RecipeQuerySet(HouseholdQuerySet["Recipe"]):
    def listed(self, household: HouseholdDTO) -> HouseholdQuerySet[Recipe]:
        """The household's recipes that weren't deleted."""
        return self.for_household(household).filter(deleted_at=None)


class Recipe(models.Model):
    """A dish the household cooks; it yields `servings` portions of one person.

    Deleting sets `deleted_at`: past log lines keep showing the recipe.
    """

    household = models.ForeignKey("accounts.Household", on_delete=models.CASCADE)
    name = models.CharField(max_length=MAX_NAME_LENGTH)
    # Unbounded: NFKD can make the name longer.
    search_name = models.TextField(editable=False)
    servings = models.FloatField()
    notes = models.TextField(blank=True, default="")
    deleted_at = models.DateTimeField(null=True)

    objects = RecipeQuerySet.as_manager()

    class Meta:
        constraints = [
            # Postgres orders NaN above Infinity, so `< inf` rejects both.
            models.CheckConstraint(
                condition=Q(servings__gt=0, servings__lt=float("inf")),
                name="recipe_servings_are_finite_and_positive",
            ),
        ]

    def __str__(self) -> str:
        return self.name

    def save(self, *args: Any, **kwargs: Any) -> None:
        self.search_name = search_text(self.name)
        super().save(*args, **kwargs)

    @cached_property
    def nutrition(self) -> Nutrition:
        """Prefetch `ingredients__food` and `ingredients__portion` for a list."""
        ingredients = [
            ({n: getattr(i.food, n) for n in NUTRIENTS}, i.grams)
            for i in self.ingredients.all()
        ]
        return nutrition_of(ingredients, self.servings)
