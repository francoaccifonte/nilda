from collections.abc import Sequence

from apps.accounts.public.dtos import HouseholdDTO
from apps.accounts.public.meal_types import MealType
from apps.catalog.public.foods import nutrients_of
from apps.catalog.public.portions import grams_of, portions_of
from apps.catalog.public.recipes import names_of
from apps.catalog.public.units import Unit
from apps.planning.domain.planned_meal_card import PlannedMealCard, RecipeRef, Ref
from apps.planning.models import PlannedMeal


def cards_of(
    household: HouseholdDTO, meals: Sequence[PlannedMeal]
) -> list[PlannedMealCard]:
    """`meals` as read, with their recipe, food and portion names."""
    recipes = names_of(household, {m.recipe_id for m in meals if m.recipe_id})
    foods = nutrients_of(household, {m.food_id for m in meals if m.food_id})
    portions = {
        p.id: p
        for food_id in {m.food_id for m in meals if m.portion_id and m.food_id}
        for p in portions_of(food_id)
    }
    cards = []
    for meal in meals:
        recipe = recipes[meal.recipe_id] if meal.recipe_id else None
        food = foods[meal.food_id] if meal.food_id else None
        portion = portions[meal.portion_id] if meal.portion_id else None
        unit = Unit(meal.unit) if meal.unit else None
        grams = None
        if meal.food_id and meal.amount is not None and unit is not None:
            grams = grams_of(meal.food_id, unit, meal.amount, meal.portion_id)
        cards.append(
            PlannedMealCard(
                meal.date,
                MealType(meal.meal_type),
                meal.people,
                RecipeRef(recipe.id, recipe.name, recipe.deleted) if recipe else None,
                Ref(food.id, food.name) if food else None,
                meal.amount,
                unit,
                Ref(portion.id, portion.description) if portion else None,
                grams,
                meal.note,
            )
        )
    return cards
