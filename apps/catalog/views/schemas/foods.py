from ninja import Schema


class FoodSummary(Schema):
    id: int
    name: str


class FoodOut(Schema):
    id: int
    name: str
    source: str
    kcal: float | None
    protein_g: float | None
    carbs_g: float | None
    fat_g: float | None
    fiber_g: float | None
    sugar_g: float | None
    sat_fat_g: float | None
    sodium_mg: float | None
