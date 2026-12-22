from apps.accounts.public.tenancy import HouseholdRequest
from apps.catalog.domain.recipe import RecipeDraft
from apps.catalog.models import Recipe
from apps.catalog.use_cases.save_recipe import SaveRecipe


class CreateRecipe(SaveRecipe):
    """Saves a recipe of the active household with its ingredients."""

    def __init__(self, *, request: HouseholdRequest, draft: RecipeDraft) -> None:
        super().__init__()
        self.request = request
        self.draft = draft

    def validate(self) -> None:
        household = self.request.household
        if household is None:
            return self.add_forbidden_error("Choose a household first")
        self._check_draft(household)

    def _perform(self) -> None:
        household = self.request.household
        assert household is not None
        recipe = Recipe.objects.create(
            household_id=household.id,
            name=self.draft.name.strip(),
            servings=self.draft.servings,
            notes=self.draft.notes,
        )
        self._save_ingredients(recipe)
        self._read(recipe, household)
