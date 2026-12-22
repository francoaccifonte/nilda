"""An amount of a food in one of its units; grams are the canonical unit."""

from dataclasses import dataclass
from enum import StrEnum


class Unit(StrEnum):
    G = "g"
    KG = "kg"
    PORTION = "portion"


GRAMS_PER_UNIT = {Unit.G: 1, Unit.KG: 1000}


@dataclass(frozen=True)
class Quantity:
    amount: float
    unit: Unit
    # What one portion weighs; only for the portion unit.
    portion_grams: float | None = None

    @property
    def grams(self) -> float:
        if self.unit is Unit.PORTION:
            assert self.portion_grams is not None
            return self.amount * self.portion_grams
        return self.amount * GRAMS_PER_UNIT[self.unit]
