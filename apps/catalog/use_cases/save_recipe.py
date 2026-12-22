from math import isfinite

from django.core.exceptions import ValidationError

from apps.accounts.public.dtos import HouseholdDTO
from apps.catalog.domain.quantity import Quantity, Unit
from apps.catalog.domain.recipe import RecipeDraft, recipe_errors
from apps.catalog.domain.recipe_card import RecipeCard
from apps.catalog.models import Food, Portion, Recipe, RecipeIngredient
from apps.catalog.use_cases.recipe_detail import RecipeDetail
from shared.use_case import UseCase


class SaveRecipe(UseCase[RecipeCard]):
    """What creating and editing a recipe share: checking `draft`, saving its
    ingredients, and answering with the saved recipe."""

    draft: RecipeDraft

    def _check_draft(self, household: HouseholdDTO) -> None:
        for error in recipe_errors(self.draft) or self._ingredient_errors(household):
            self.add_error(ValidationError(error))

    def _ingredient_errors(self, household: HouseholdDTO) -> list[str]:
        """Each food must be visible to the household and each portion its food's."""
        ingredients = self.draft.ingredients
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
                grams = Quantity(
                    ingredient.amount, ingredient.unit, portion.grams
                ).grams
            else:
                errors.append("Unknown portion")
                continue
            if not isfinite(grams):
                # A finite amount of kilograms or portions can weigh more than
                # floats hold.
                errors.append("Amount must be a finite number")
        return list(dict.fromkeys(errors))

    def _save_ingredients(self, recipe: Recipe) -> None:
        recipe.ingredients.all().delete()
        RecipeIngredient.objects.bulk_create(
            RecipeIngredient(
                recipe=recipe,
                food_id=i.food_id,
                amount=i.amount,
                unit=i.unit,
                portion_id=i.portion_id,
            )
            for i in self.draft.ingredients
        )

    def _read(self, recipe: Recipe, household: HouseholdDTO) -> None:
        self.result = self.chain(
            RecipeDetail, recipe_id=recipe.id, household=household
        ).result
