from dataclasses import dataclass


@dataclass(frozen=True)
class FoodDTO:
    id: int
    name: str


@dataclass(frozen=True)
class NutrientsDTO(FoodDTO):
    """A food's nutrients per 100 g; None means unknown."""

    kcal: float | None
    protein_g: float | None
    carbs_g: float | None
    fat_g: float | None
    fiber_g: float | None
    sugar_g: float | None
    sat_fat_g: float | None
    sodium_mg: float | None


@dataclass(frozen=True)
class PortionDTO:
    id: int
    description: str
    grams: float


@dataclass(frozen=True)
class ServingDTO:
    """A recipe's macros per serving; None means no ingredient knows it."""

    id: int
    name: str
    kcal: float | None
    protein_g: float | None
    carbs_g: float | None
    fat_g: float | None
    # No ingredients, or one with an unknown macro.
    incomplete: bool


@dataclass(frozen=True)
class RecipeNameDTO:
    id: int
    name: str
    deleted: bool
