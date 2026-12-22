"""The nutrients a log reports. A value is None when no line knows it."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

MACROS = ("kcal", "protein_g", "carbs_g", "fat_g")


@dataclass(frozen=True)
class Macros:
    kcal: float | None
    protein_g: float | None
    carbs_g: float | None
    fat_g: float | None
    # Some value is unknown for some line: the known ones are summed.
    incomplete: bool


def eaten(per_100_g: Mapping[str, float | None], grams: float) -> Macros:
    values = {m: per_100_g[m] for m in MACROS}
    return Macros(
        **{m: None if v is None else v * grams / 100 for m, v in values.items()},
        incomplete=None in values.values(),
    )


def eaten_servings(
    per_serving: Mapping[str, float | None], servings: float, incomplete: bool
) -> Macros:
    """`servings` of a recipe; `incomplete` when the recipe is."""
    values = {m: per_serving[m] for m in MACROS}
    return Macros(
        **{m: None if v is None else v * servings for m, v in values.items()},
        incomplete=incomplete or None in values.values(),
    )


def total(parts: Sequence[Macros]) -> Macros:
    sums: dict[str, float | None] = {}
    for macro in MACROS:
        known = [v for p in parts if (v := getattr(p, macro)) is not None]
        sums[macro] = sum(known) if known or not parts else None
    return Macros(**sums, incomplete=any(p.incomplete for p in parts))
