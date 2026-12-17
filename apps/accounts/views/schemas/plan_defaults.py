from typing import Annotated

from ninja import Schema
from pydantic import Field

from apps.accounts.domain.plan_defaults import (
    MAX_LENGTH_DAYS,
    MIN_LENGTH_DAYS,
    MONDAY,
    SUNDAY,
)
from apps.accounts.public.meal_types import MealType


class PlanDefaultsOut(Schema):
    start_weekday: int
    length_days: int
    meal_types: list[MealType]


class PlanDefaultsUpdate(Schema):
    start_weekday: Annotated[int, Field(ge=MONDAY, le=SUNDAY)]
    length_days: Annotated[int, Field(ge=MIN_LENGTH_DAYS, le=MAX_LENGTH_DAYS)]
    meal_types: Annotated[list[MealType], Field(min_length=1)]
