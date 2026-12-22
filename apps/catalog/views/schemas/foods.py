from ninja import Schema


class FoodSummary(Schema):
    id: int
    name: str


class Nutrients(Schema):
    kcal: float | None = None
    protein_g: float | None = None
    carbs_g: float | None = None
    fat_g: float | None = None
    fiber_g: float | None = None
    sugar_g: float | None = None
    sat_fat_g: float | None = None
    sodium_mg: float | None = None


class PortionOut(Schema):
    id: int
    description: str
    grams: float


class FoodOut(Nutrients):
    id: int
    name: str
    source: str
    portions: list[PortionOut]


class FoodIn(Nutrients):
    """A package label: the nutrients are per `grams` g."""

    name: str
    grams: float = 100
