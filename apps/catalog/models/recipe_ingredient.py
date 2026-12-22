from django.db import models
from django.db.models import Q

from apps.catalog.domain.quantity import Quantity, Unit


class RecipeIngredient(models.Model):
    """`amount` `unit`s of a food in a recipe: grams, kilograms or portions."""

    recipe = models.ForeignKey(
        "catalog.Recipe", on_delete=models.CASCADE, related_name="ingredients"
    )
    food = models.ForeignKey("catalog.Food", on_delete=models.CASCADE)
    amount = models.FloatField()
    unit = models.CharField(max_length=10, choices=[(u.value, u.value) for u in Unit])
    portion = models.ForeignKey("catalog.Portion", null=True, on_delete=models.CASCADE)

    class Meta:
        # The order they were entered in.
        ordering = ["id"]
        constraints = [
            # Postgres orders NaN above Infinity, so `< inf` rejects both.
            models.CheckConstraint(
                condition=Q(amount__gt=0, amount__lt=float("inf")),
                name="recipe_ingredient_amount_is_finite_and_positive",
            ),
            models.CheckConstraint(
                condition=Q(unit__in=[u.value for u in Unit]),
                name="recipe_ingredient_unit_is_known",
            ),
            models.CheckConstraint(
                condition=Q(unit=Unit.PORTION.value, portion__isnull=False)
                | (~Q(unit=Unit.PORTION.value) & Q(portion=None)),
                name="recipe_ingredient_portion_iff_portion_unit",
            ),
        ]

    def __str__(self) -> str:
        unit = f"× portion {self.portion_id}" if self.portion_id else self.unit
        return f"{self.amount} {unit} of food {self.food_id}"

    @property
    def grams(self) -> float:
        portion_grams = self.portion.grams if self.portion else None
        return Quantity(self.amount, Unit(self.unit), portion_grams).grams
