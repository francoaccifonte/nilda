from collections.abc import Iterable
from dataclasses import asdict

from apps.accounts.public.dtos import HouseholdDTO
from apps.catalog.models import Recipe
from apps.catalog.public.dtos import RecipeNameDTO, ServingDTO
from apps.catalog.use_cases.read_recipes import ReadRecipes


def is_listed(household: HouseholdDTO, recipe_id: int) -> bool:
    """Whether the recipe is the household's and wasn't deleted."""
    return Recipe.objects.listed(household).filter(id=recipe_id).exists()


def per_serving_of(
    household: HouseholdDTO, recipe_ids: Iterable[int]
) -> dict[int, ServingDTO]:
    """The household's recipes among `recipe_ids`, deleted ones included."""
    recipes = Recipe.objects.for_household(household).filter(id__in=list(recipe_ids))
    cards = ReadRecipes.perform_or_raise(recipes=recipes).result or []
    return {
        card.id: ServingDTO(
            card.id, card.name, **asdict(card.per_serving), incomplete=card.incomplete
        )
        for card in cards
    }


def names_of(
    household: HouseholdDTO, recipe_ids: Iterable[int]
) -> dict[int, RecipeNameDTO]:
    """The household's recipes among `recipe_ids`, deleted ones included."""
    recipes = Recipe.objects.for_household(household).filter(id__in=list(recipe_ids))
    return {
        r.id: RecipeNameDTO(r.id, r.name, r.deleted_at is not None) for r in recipes
    }
