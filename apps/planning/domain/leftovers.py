"""Leftovers: a recipe meal cooked for later slots too."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date

from apps.accounts.public.meal_types import MealType

MEAL_TYPES = list(MealType)


@dataclass(frozen=True)
class Slot:
    date: date
    meal_type: MealType

    def is_after(self, other: Slot) -> bool:
        """Later date, or the same date and a later meal type of the day."""
        order = MEAL_TYPES.index
        return (self.date, order(self.meal_type)) > (
            other.date,
            order(other.meal_type),
        )


@dataclass(frozen=True)
class LeftoverTarget:
    slot: Slot
    # None: a new leftover takes the source's, an existing one keeps its own.
    people: int | None = None


def target_errors(source: Slot, targets: Sequence[LeftoverTarget]) -> list[str]:
    errors = []
    slots = [t.slot for t in targets]
    if len(set(slots)) < len(slots):
        errors.append("Each target slot can be listed once")
    if any(not s.is_after(source) for s in slots):
        errors.append("Leftovers must be in later slots")
    if any(t.people is not None and t.people < 1 for t in targets):
        errors.append("People must be at least 1")
    return errors
