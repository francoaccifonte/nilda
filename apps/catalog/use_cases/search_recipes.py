from apps.accounts.public.dtos import HouseholdDTO
from apps.catalog.domain.search_text import search_text
from apps.catalog.models import Recipe
from shared.use_case import UseCase


class SearchRecipes(UseCase[list[Recipe]]):
    """The household's recipes whose name contains every word of `query` (all of
    them for an empty query); only the incomplete ones, or only the others, when
    `incomplete` is given."""

    def __init__(
        self,
        *,
        household: HouseholdDTO | None,
        query: str = "",
        incomplete: bool | None = None,
    ) -> None:
        super().__init__()
        self.household = household
        self.query = query
        self.incomplete = incomplete

    def validate(self) -> None:
        if self.household is None:
            self.add_forbidden_error("Choose a household first")

    def _perform(self) -> None:
        assert self.household is not None
        recipes = Recipe.objects.listed(self.household).prefetch_related(
            "ingredients__food", "ingredients__portion"
        )
        for word in search_text(self.query).split():
            recipes = recipes.filter(search_name__contains=word)
        self.result = [
            recipe
            for recipe in recipes.order_by("name", "id")
            if self.incomplete is None or recipe.nutrition.incomplete == self.incomplete
        ]
