"""Checking a draft's ingredients against the catalog, and saving them."""

from math import isfinite

from apps.accounts.public.dtos import HouseholdDTO
from apps.catalog.domain.quantity import Quantity, Unit
from apps.catalog.domain.recipe import IngredientDraft
from apps.catalog.models import Food, Portion, Recipe, RecipeIngredient


def ingredient_errors(
    household: HouseholdDTO, ingredients: list[IngredientDraft]
) -> list[str]:
    """Each food must be visible to the household and each portion its food's."""
    food_ids = {i.food_id for i in ingredients}
    visible = set(
        Food.objects.visible_to(household)
        .filter(id__in=food_ids)
        .values_list("id", flat=True)
    )
    portion_ids = {i.portion_id for i in ingredients if i.portion_id is not None}
    portions = {p.id: p for p in Portion.objects.filter(id__in=portion_ids)}
    errors = []
    for ingredient in ingredients:
        if ingredient.food_id not in visible:
            errors.append("Unknown food")
            continue
        if ingredient.unit is not Unit.PORTION:
            grams = Quantity(ingredient.amount, ingredient.unit).grams
        elif (
            portion := portions.get(ingredient.portion_id)  # type: ignore[arg-type]
        ) and portion.food_id == ingredient.food_id:
            grams = Quantity(ingredient.amount, ingredient.unit, portion.grams).grams
        else:
            errors.append("Unknown portion")
            continue
        if not isfinite(grams):
            # A finite amount of kilograms or portions can weigh more than floats hold.
            errors.append("Amount must be a finite number")
    return list(dict.fromkeys(errors))


def replace_ingredients(recipe: Recipe, ingredients: list[IngredientDraft]) -> None:
    recipe.ingredients.all().delete()
    RecipeIngredient.objects.bulk_create(
        RecipeIngredient(
            recipe=recipe,
            food_id=i.food_id,
            amount=i.amount,
            unit=i.unit,
            portion_id=i.portion_id,
        )
        for i in ingredients
    )
