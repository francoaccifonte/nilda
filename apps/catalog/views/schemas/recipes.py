from ninja import Schema

from apps.catalog.domain.quantity import Unit
from apps.catalog.domain.recipe import IngredientDraft, RecipeDraft
from apps.catalog.models import Recipe, RecipeIngredient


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

    @staticmethod
    def resolve_food_name(ingredient: RecipeIngredient) -> str:
        return ingredient.food.name


class RecipeSummary(Schema):
    id: int
    name: str
    incomplete: bool

    @staticmethod
    def resolve_incomplete(recipe: Recipe) -> bool:
        return recipe.nutrition.incomplete


class RecipeOut(RecipeSummary):
    servings: float
    notes: str
    deleted: bool
    ingredients: list[IngredientOut]
    total: MacrosOut
    per_serving: MacrosOut

    @staticmethod
    def resolve_deleted(recipe: Recipe) -> bool:
        return recipe.deleted_at is not None

    @staticmethod
    def resolve_ingredients(recipe: Recipe) -> list[RecipeIngredient]:
        return list(recipe.ingredients.all())

    @staticmethod
    def resolve_total(recipe: Recipe) -> object:
        return recipe.nutrition.total

    @staticmethod
    def resolve_per_serving(recipe: Recipe) -> object:
        return recipe.nutrition.per_serving
