from django.utils import timezone

from apps.accounts.public.tenancy import HouseholdRequest
from apps.catalog.models import Recipe
from shared.use_case import UseCase


class DeleteRecipe(UseCase[None]):
    """Hides a recipe from lists and search; it stays readable by id."""

    def __init__(self, *, request: HouseholdRequest, recipe_id: int) -> None:
        super().__init__()
        self.request = request
        self.recipe_id = recipe_id

    def validate(self) -> None:
        household = self.request.household
        if household is None:
            return self.add_forbidden_error("Choose a household first")
        if not Recipe.objects.listed(household).filter(id=self.recipe_id).exists():
            self.add_not_found_error("Not Found")

    def _perform(self) -> None:
        Recipe.objects.filter(id=self.recipe_id).update(deleted_at=timezone.now())
