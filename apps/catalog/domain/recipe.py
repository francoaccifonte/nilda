"""A recipe as entered, before it's saved: name, servings, notes and ingredients."""

from dataclasses import dataclass, field
from math import isfinite

from apps.catalog.domain.food_label import MAX_NAME_LENGTH
from apps.catalog.domain.quantity import Unit


@dataclass(frozen=True)
class IngredientDraft:
    """`amount` `unit`s of a food; `portion_id` only for the portion unit."""

    food_id: int
    amount: float
    unit: Unit = Unit.G
    portion_id: int | None = None


@dataclass(frozen=True)
class RecipeDraft:
    name: str
    # One person's portions the recipe yields.
    servings: float
    notes: str = ""
    ingredients: list[IngredientDraft] = field(default_factory=list)


def recipe_errors(draft: RecipeDraft) -> list[str]:
    """What's wrong with the draft on its own, without looking up its foods."""
    errors = []
    if not draft.name.strip():
        errors.append("Name is required")
    if len(draft.name.strip()) > MAX_NAME_LENGTH:
        errors.append(f"Name can't be longer than {MAX_NAME_LENGTH} characters")
    if error := _positive_error("Servings", draft.servings):
        errors.append(error)
    for ingredient in draft.ingredients:
        errors += _ingredient_errors(ingredient)
    # Several ingredients can share an error: it's reported once.
    return list(dict.fromkeys(errors))


def _ingredient_errors(ingredient: IngredientDraft) -> list[str]:
    errors = []
    if error := _positive_error("Amount", ingredient.amount):
        errors.append(error)
    if ingredient.unit is Unit.PORTION and ingredient.portion_id is None:
        errors.append("Portion is required for the portion unit")
    if ingredient.unit is not Unit.PORTION and ingredient.portion_id is not None:
        errors.append("Portion is only allowed with the portion unit")
    return errors


def _positive_error(label: str, value: float) -> str | None:
    if not isfinite(value):
        return f"{label} must be a finite number"
    if value <= 0:
        return f"{label} must be more than 0"
    return None
