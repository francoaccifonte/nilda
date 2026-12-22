from collections.abc import Iterable
from dataclasses import asdict

from apps.accounts.public.dtos import HouseholdDTO
from apps.catalog.models import Recipe
from apps.catalog.public.dtos import ServingDTO


def is_listed(household: HouseholdDTO, recipe_id: int) -> bool:
    """Whether the recipe is the household's and wasn't deleted."""
    return Recipe.objects.listed(household).filter(id=recipe_id).exists()


def servings_of(
    household: HouseholdDTO, recipe_ids: Iterable[int]
) -> dict[int, ServingDTO]:
    """The household's recipes among `recipe_ids`, deleted ones included."""
    recipes = (
        Recipe.objects.for_household(household)
        .filter(id__in=list(recipe_ids))
        .prefetch_related("ingredients__food", "ingredients__portion")
    )
    return {
        recipe.id: ServingDTO(
            recipe.id,
            recipe.name,
            **asdict(recipe.nutrition.per_serving),
            incomplete=recipe.nutrition.incomplete,
        )
        for recipe in recipes
    }
