from django.db import models
from django.db.models import Q


class Portion(models.Model):
    """The unit a food is counted in ("unidad", "diente") and what one weighs; a food
    without one is weighed in grams."""

    food = models.ForeignKey(
        "catalog.Food", on_delete=models.CASCADE, related_name="portions"
    )
    description = models.TextField()
    grams = models.FloatField()

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(fields=["food"], name="portion_one_per_food"),
            # Postgres orders NaN above Infinity, so `< inf` rejects both.
            models.CheckConstraint(
                condition=Q(grams__gt=0, grams__lt=float("inf")),
                name="portion_grams_are_finite_and_positive",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.description} ({self.grams} g)"
