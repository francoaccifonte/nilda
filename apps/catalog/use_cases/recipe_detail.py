from apps.accounts.public.dtos import HouseholdDTO
from apps.catalog.domain.recipe_card import RecipeCard
from apps.catalog.models import Recipe
from apps.catalog.use_cases.read_recipes import ReadRecipes
from shared.use_case import UseCase


class RecipeDetail(UseCase[RecipeCard]):
    """A recipe of the household, deleted ones included, with its ingredients."""

    def __init__(self, *, recipe_id: int, household: HouseholdDTO | None) -> None:
        super().__init__()
        self.recipe_id = recipe_id
        self.household = household

    def validate(self) -> None:
        if self.household is None:
            return self.add_forbidden_error("Choose a household first")
        self.recipes = Recipe.objects.for_household(self.household).filter(
            id=self.recipe_id
        )
        if not self.recipes.exists():
            self.add_not_found_error("Not Found")

    def _perform(self) -> None:
        [self.result] = self.chain(ReadRecipes, recipes=self.recipes).result or []
