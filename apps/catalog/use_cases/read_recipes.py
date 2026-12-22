from django.db.models import QuerySet

from apps.catalog.domain.macros import MACROS
from apps.catalog.domain.quantity import Quantity, Unit
from apps.catalog.domain.recipe_card import (
    IngredientLine,
    IngredientPortion,
    RecipeCard,
)
from apps.catalog.domain.recipe_nutrition import nutrition_of
from apps.catalog.models import Recipe, RecipeIngredient
from shared.use_case import UseCase


class ReadRecipes(UseCase[list[RecipeCard]]):
    """`recipes` as cards, in their order: ingredients weighed, macros added up."""

    def __init__(self, *, recipes: QuerySet[Recipe]) -> None:
        super().__init__()
        self.recipes = recipes

    def _perform(self) -> None:
        recipes = self.recipes.prefetch_related(
            "ingredients__food", "ingredients__portion"
        )
        self.result = [_card(recipe) for recipe in recipes]


def _card(recipe: Recipe) -> RecipeCard:
    ingredients = list(recipe.ingredients.all())
    lines = [_line(i) for i in ingredients]
    nutrition = nutrition_of(
        [
            ({m: getattr(i.food, m) for m in MACROS}, line.grams)
            for i, line in zip(ingredients, lines, strict=True)
        ],
        recipe.servings,
    )
    return RecipeCard(
        recipe.id,
        recipe.name,
        recipe.servings,
        recipe.notes,
        recipe.deleted_at is not None,
        lines,
        nutrition.total,
        nutrition.per_serving,
        nutrition.incomplete,
    )


def _line(ingredient: RecipeIngredient) -> IngredientLine:
    portion = ingredient.portion
    quantity = Quantity(
        ingredient.amount, Unit(ingredient.unit), portion.grams if portion else None
    )
    return IngredientLine(
        ingredient.food_id,
        ingredient.food.name,
        ingredient.amount,
        quantity.unit,
        IngredientPortion(portion.id, portion.description) if portion else None,
        quantity.grams,
    )
