from dataclasses import dataclass

from apps.accounts.public.meal_types import MealType


@dataclass(frozen=True)
class HouseholdDTO:
    id: int
    name: str
    time_zone: str


@dataclass(frozen=True)
class MemberDTO:
    user_id: int
    email: str
    role: str


@dataclass(frozen=True)
class MembershipDTO:
    household: HouseholdDTO
    role: str


@dataclass(frozen=True)
class PlanDefaultsDTO:
    start_weekday: int
    length_days: int
    meal_types: list[MealType]
