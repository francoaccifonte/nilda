from django.core.exceptions import ValidationError

from apps.accounts.public.tenancy import HouseholdRequest
from apps.catalog.domain.recipe import RecipeDraft, recipe_errors
from apps.catalog.models import Recipe
from apps.catalog.use_cases.recipe_ingredients import (
    ingredient_errors,
    replace_ingredients,
)
from shared.use_case import UseCase


class CreateRecipe(UseCase[Recipe]):
    """Saves a recipe of the active household with its ingredients."""

    def __init__(self, *, request: HouseholdRequest, draft: RecipeDraft) -> None:
        super().__init__()
        self.request = request
        self.draft = draft

    def validate(self) -> None:
        household = self.request.household
        if household is None:
            return self.add_forbidden_error("Choose a household first")
        errors = recipe_errors(self.draft) or ingredient_errors(
            household, self.draft.ingredients
        )
        for error in errors:
            self.add_error(ValidationError(error))

    def _perform(self) -> None:
        household = self.request.household
        assert household is not None
        recipe = Recipe.objects.create(
            household_id=household.id,
            name=self.draft.name.strip(),
            servings=self.draft.servings,
            notes=self.draft.notes,
        )
        replace_ingredients(recipe, self.draft.ingredients)
        self.result = recipe
