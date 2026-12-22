from apps.accounts.public.tenancy import HouseholdRequest
from apps.catalog.domain.recipe import RecipeDraft
from apps.catalog.models import Recipe
from apps.catalog.use_cases.save_recipe import SaveRecipe


class UpdateRecipe(SaveRecipe):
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
        self._check_draft(household)

    def _perform(self) -> None:
        household = self.request.household
        assert household is not None and self.recipe is not None
        self.recipe.name = self.draft.name.strip()
        self.recipe.servings = self.draft.servings
        self.recipe.notes = self.draft.notes
        self.recipe.save()
        self._save_ingredients(self.recipe)
        self._read(self.recipe, household)
