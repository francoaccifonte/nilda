from apps.accounts.public.dtos import HouseholdDTO
from apps.catalog.domain.recipe_card import RecipeCard
from apps.catalog.domain.search_text import search_text
from apps.catalog.models import Recipe
from apps.catalog.use_cases.read_recipes import ReadRecipes
from shared.use_case import UseCase


class SearchRecipes(UseCase[list[RecipeCard]]):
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
        recipes = Recipe.objects.listed(self.household)
        for word in search_text(self.query).split():
            recipes = recipes.filter(search_name__contains=word)
        cards = self.chain(ReadRecipes, recipes=recipes.order_by("name", "id")).result
        self.result = [
            card
            for card in cards or []
            if self.incomplete is None or card.incomplete == self.incomplete
        ]
