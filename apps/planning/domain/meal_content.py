"""What a planned meal is: a recipe, a food with its amount per person, or only
a note."""

from dataclasses import dataclass
from math import isfinite

from apps.catalog.public.units import Unit


@dataclass(frozen=True)
class MealContent:
    recipe_id: int | None = None
    food_id: int | None = None
    amount: float | None = None
    unit: Unit | None = None
    portion_id: int | None = None
    note: str = ""


def content_errors(content: MealContent) -> list[str]:
    c = content
    if c.recipe_id is not None and c.food_id is not None:
        return ["A meal has a recipe or a food, not both"]
    if c.recipe_id is None and c.food_id is None and not c.note.strip():
        return ["A meal needs a recipe, a food or a note"]
    if c.food_id is None:
        if (c.amount, c.unit, c.portion_id) != (None, None, None):
            return ["Amount, unit and portion are only for foods"]
        return []
    errors = []
    if c.amount is None or c.unit is None:
        errors.append("A food needs an amount and a unit")
    elif not isfinite(c.amount):
        errors.append("Amount must be a finite number")
    elif c.amount <= 0:
        errors.append("Amount must be more than 0")
    if c.unit is Unit.PORTION and c.portion_id is None:
        errors.append("Portion is required for the portion unit")
    if c.unit is not Unit.PORTION and c.portion_id is not None:
        errors.append("Portion is only allowed with the portion unit")
    return errors


def people_error(people: int) -> str | None:
    return "People must be at least 1" if people < 1 else None
