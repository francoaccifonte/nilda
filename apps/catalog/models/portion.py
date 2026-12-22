from django.db import models
from django.db.models import Q


class Portion(models.Model):
    """A named measure of a food ("1 large", "1 cup") and what it weighs."""

    food = models.ForeignKey(
        "catalog.Food", on_delete=models.CASCADE, related_name="portions"
    )
    description = models.TextField()
    grams = models.FloatField()

    class Meta:
        # The seed's order: USDA lists a food's usual measure first.
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(
                fields=["food", "description"], name="portion_food_description"
            ),
            # Postgres orders NaN above Infinity, so `< inf` rejects both.
            models.CheckConstraint(
                condition=Q(grams__gt=0, grams__lt=float("inf")),
                name="portion_grams_are_finite_and_positive",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.description} ({self.grams} g)"
