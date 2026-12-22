from django.core.exceptions import ValidationError

from apps.accounts.public.tenancy import HouseholdRequest
from apps.catalog.domain.recipe import RecipeDraft, recipe_errors
from apps.catalog.models import Recipe
from apps.catalog.use_cases.recipe_ingredients import (
    ingredient_errors,
    replace_ingredients,
)
from shared.use_case import UseCase


class UpdateRecipe(UseCase[Recipe]):
    """Any member may edit the household's recipes; the draft replaces everything."""

    def __init__(
        self, *, request: HouseholdRequest, recipe_id: int, draft: RecipeDraft
    ) -> None:
        super().__init__()
        self.request = request
        self.recipe_id = recipe_id
        self.draft = draft

    def validate(self) -> None:
        household = self.request.household
        if household is None:
            return self.add_forbidden_error("Choose a household first")
        self.recipe = Recipe.objects.listed(household).filter(id=self.recipe_id).first()
        if self.recipe is None:
            return self.add_not_found_error("Not Found")
        errors = recipe_errors(self.draft) or ingredient_errors(
            household, self.draft.ingredients
        )
        for error in errors:
            self.add_error(ValidationError(error))

    def _perform(self) -> None:
        assert self.recipe is not None
        self.recipe.name = self.draft.name.strip()
        self.recipe.servings = self.draft.servings
        self.recipe.notes = self.draft.notes
        self.recipe.save()
        replace_ingredients(self.recipe, self.draft.ingredients)
        self.result = self.recipe
