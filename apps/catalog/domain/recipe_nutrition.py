"""A recipe's macros: the sum of its ingredients, and that sum per serving."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from apps.catalog.domain.macros import MACROS, sum_known


@dataclass(frozen=True)
class Macros:
    """None when no ingredient knows the value."""

    kcal: float | None
    protein_g: float | None
    carbs_g: float | None
    fat_g: float | None


@dataclass(frozen=True)
class Nutrition:
    total: Macros
    per_serving: Macros
    # No ingredients, or some ingredient's food has an unknown macro.
    incomplete: bool


# An ingredient: its food's nutrients per 100 g, and its grams.
Ingredient = tuple[Mapping[str, float | None], float]


def nutrition_of(ingredients: Sequence[Ingredient], servings: float) -> Nutrition:
    total = {
        macro: sum_known(
            [
                None if (value := per_100_g[macro]) is None else value * grams / 100
                for per_100_g, grams in ingredients
            ]
        )
        for macro in MACROS
    }
    per_serving = {m: None if v is None else v / servings for m, v in total.items()}
    unknown = any(per_100_g[m] is None for per_100_g, _ in ingredients for m in MACROS)
    return Nutrition(Macros(**total), Macros(**per_serving), not ingredients or unknown)
