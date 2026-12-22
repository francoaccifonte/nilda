from ninja import Schema

from apps.catalog.domain.quantity import Unit
from apps.catalog.domain.recipe import IngredientDraft, RecipeDraft


class IngredientIn(Schema):
    food_id: int
    amount: float
    unit: Unit = Unit.G
    portion_id: int | None = None


class RecipeIn(Schema):
    """Saving replaces the whole recipe, its ingredients included."""

    name: str
    servings: float
    notes: str = ""
    ingredients: list[IngredientIn] = []

    def draft(self) -> RecipeDraft:
        ingredients = [IngredientDraft(**i.model_dump()) for i in self.ingredients]
        return RecipeDraft(self.name, self.servings, self.notes, ingredients)


class MacrosOut(Schema):
    """None when no ingredient knows the value."""

    kcal: float | None
    protein_g: float | None
    carbs_g: float | None
    fat_g: float | None


class IngredientPortionOut(Schema):
    id: int
    description: str


class IngredientOut(Schema):
    """As entered (`amount` `unit`s, or `amount` × `portion`), and its `grams`."""

    food_id: int
    food_name: str
    amount: float
    unit: Unit
    portion: IngredientPortionOut | None
    grams: float


class RecipeSummary(Schema):
    id: int
    name: str
    incomplete: bool


class RecipeOut(RecipeSummary):
    servings: float
    notes: str
    deleted: bool
    ingredients: list[IngredientOut]
    total: MacrosOut
    per_serving: MacrosOut
