from datetime import date

from ninja import Router, Status
from ninja.security import django_auth

from apps.accounts.public.meal_types import MealType
from apps.accounts.public.tenancy import HouseholdRequest
from apps.planning.domain.planned_meal_card import PlannedMealCard
from apps.planning.use_cases.save_leftovers import SaveLeftovers
from apps.planning.views.planned_meals import ERRORS, PATH
from apps.planning.views.schemas.planned_meals import LeftoversIn, PlannedMealOut
from shared.use_case_helpers import render_use_case

router = Router(auth=django_auth)


@router.put(
    f"{PATH}/{{day}}/{{meal_type}}/leftovers",
    response={200: list[PlannedMealOut]} | ERRORS,
)
def save_leftovers(
    request: HouseholdRequest, day: date, meal_type: MealType, data: LeftoversIn
) -> Status[list[PlannedMealCard] | None]:
    """The source meal, then its leftovers in slot order."""
    meals = render_use_case(
        SaveLeftovers,
        request=request,
        day=day,
        meal_type=meal_type,
        targets=data.leftover_targets(),
    )
    return Status(200, meals)
