from collections.abc import Iterable

from apps.accounts.public.dtos import HouseholdDTO
from apps.catalog.domain.nutrients import NUTRIENTS
from apps.catalog.models import Food
from apps.catalog.public.dtos import FoodDTO, NutrientsDTO
from apps.catalog.use_cases.search_foods import SearchFoods


def search_foods(household: HouseholdDTO | None, q: str) -> list[FoodDTO]:
    foods = SearchFoods.perform_or_raise(query=q, household=household).result or []
    return [FoodDTO(food.id, food.name) for food in foods]


def nutrients_of(
    household: HouseholdDTO | None, food_ids: Iterable[int]
) -> dict[int, NutrientsDTO]:
    """The foods visible to `household` among `food_ids`; others are left out."""
    foods = Food.objects.visible_to(household).filter(id__in=list(food_ids))
    return {
        food.id: NutrientsDTO(
            food.id, food.name, **{n: getattr(food, n) for n in NUTRIENTS}
        )
        for food in foods
    }
