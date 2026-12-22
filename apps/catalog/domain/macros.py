"""The macros the log and recipes report, and how the parts of a whole add up."""

from collections.abc import Sequence

MACROS = ("kcal", "protein_g", "carbs_g", "fat_g")


def sum_known(values: Sequence[float | None]) -> float | None:
    """The sum of the known values; None when there are values and none is known."""
    known = [v for v in values if v is not None]
    return sum(known) if known or not values else None
