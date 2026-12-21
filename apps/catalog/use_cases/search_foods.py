from apps.accounts.public.dtos import HouseholdDTO
from apps.catalog.domain.search_text import search_text
from apps.catalog.models import Food
from shared.use_case import UseCase

LIMIT = 50


class SearchFoods(UseCase[list[Food]]):
    """Visible foods whose name contains every word of `query`."""

    def __init__(self, *, query: str, household: HouseholdDTO | None) -> None:
        super().__init__()
        self.query = query
        self.household = household

    def _perform(self) -> None:
        words = search_text(self.query).split()
        if not words:
            self.result = []
            return
        foods = Food.objects.visible_to(self.household)
        for word in words:
            foods = foods.filter(search_name__contains=word)
        self.result = list(foods.order_by("name")[:LIMIT])
