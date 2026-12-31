from collections.abc import Sequence

from django.db.models import Sum

from apps.accounts.public.dtos import HouseholdDTO
from apps.accounts.public.meal_types import MealType
from apps.catalog.public.foods import nutrients_of
from apps.catalog.public.portions import grams_of, portions_of
from apps.catalog.public.recipes import names_of
from apps.catalog.public.units import Unit
from apps.planning.domain.leftovers import Slot
from apps.planning.domain.planned_meal_card import PlannedMealCard, RecipeRef, Ref
from apps.planning.models import PlannedMeal


def sources_of(meals: Sequence[PlannedMeal]) -> dict[int, PlannedMeal]:
    """The source meals of the leftovers among `meals`, by id."""
    ids = {m.leftover_of_id for m in meals if m.leftover_of_id}
    return {m.id: m for m in PlannedMeal.objects.filter(id__in=ids)}


def recipe_id_of(meal: PlannedMeal, sources: dict[int, PlannedMeal]) -> int | None:
    """The recipe the meal eats: its own, or its source's for a leftover."""
    if meal.leftover_of_id:
        return sources[meal.leftover_of_id].recipe_id
    return meal.recipe_id


def cards_of(
    household: HouseholdDTO, meals: Sequence[PlannedMeal]
) -> list[PlannedMealCard]:
    """`meals` as read, with their recipe, food and portion names."""
    sources = sources_of(meals)
    recipe_ids = {r for m in meals if (r := recipe_id_of(m, sources))}
    recipes = names_of(household, recipe_ids)
    foods = nutrients_of(household, {m.food_id for m in meals if m.food_id})
    portions = {
        p.id: p
        for food_id in {m.food_id for m in meals if m.portion_id and m.food_id}
        for p in portions_of(food_id)
    }
    leftover_people = dict(
        PlannedMeal.objects.filter(
            leftover_of_id__in=[m.id for m in meals if m.recipe_id]
        )
        .values("leftover_of_id")
        .annotate(people=Sum("people"))
        .values_list("leftover_of_id", "people")
    )
    cards = []
    for meal in meals:
        recipe_id = recipe_id_of(meal, sources)
        recipe = recipes[recipe_id] if recipe_id else None
        food = foods[meal.food_id] if meal.food_id else None
        portion = portions[meal.portion_id] if meal.portion_id else None
        unit = Unit(meal.unit) if meal.unit else None
        grams = None
        if meal.food_id and meal.amount is not None and unit is not None:
            grams = grams_of(meal.food_id, unit, meal.amount, meal.portion_id)
        source = sources.get(meal.leftover_of_id) if meal.leftover_of_id else None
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
                Slot(source.date, MealType(source.meal_type)) if source else None,
                meal.people + leftover_people.get(meal.id, 0)
                if meal.recipe_id
                else None,
            )
        )
    return cards
