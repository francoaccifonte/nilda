from apps.accounts.public.dtos import HouseholdDTO
from apps.catalog.models import Recipe
from shared.use_case import UseCase


class RecipeDetail(UseCase[Recipe]):
    """A recipe of the household, deleted ones included, with its ingredients."""

    def __init__(self, *, recipe_id: int, household: HouseholdDTO | None) -> None:
        super().__init__()
        self.recipe_id = recipe_id
        self.household = household

    def validate(self) -> None:
        if self.household is None:
            return self.add_forbidden_error("Choose a household first")
        self.recipe = (
            Recipe.objects.for_household(self.household)
            .prefetch_related("ingredients__food", "ingredients__portion")
            .filter(id=self.recipe_id)
            .first()
        )
        if self.recipe is None:
            self.add_not_found_error("Not Found")

    def _perform(self) -> None:
        self.result = self.recipe
