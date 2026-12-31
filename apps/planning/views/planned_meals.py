from datetime import date

from ninja import Router, Status
from ninja.params import P, QueryEx
from ninja.security import django_auth

from apps.accounts.public.meal_types import MealType
from apps.accounts.public.tenancy import HouseholdRequest
from apps.planning.domain.planned_meal_card import PlannedMealCard
from apps.planning.domain.window import Window
from apps.planning.use_cases.current_window import CurrentWindow
from apps.planning.use_cases.delete_planned_meal import DeletePlannedMeal
from apps.planning.use_cases.read_planned_meals import PlannedRange, ReadPlannedMeals
from apps.planning.use_cases.save_planned_meal import SavePlannedMeal
from apps.planning.views.schemas.planned_meals import (
    PlannedMealIn,
    PlannedMealOut,
    PlannedRangeOut,
    WindowOut,
)
from shared.schemas import Message
from shared.use_case_helpers import render_use_case

router = Router(auth=django_auth)

ERRORS = {403: Message, 404: Message, 422: Message}
PATH = "/planned-meals"


@router.get(PATH, response={200: PlannedRangeOut} | ERRORS)
def read_planned_meals(
    request: HouseholdRequest,
    start: QueryEx[date, P(alias="from")],
    end: QueryEx[date, P(alias="to")],
) -> Status[PlannedRange | None]:
    planned = render_use_case(ReadPlannedMeals, request=request, start=start, end=end)
    return Status(200, planned)


@router.get(f"{PATH}/current-window", response={200: WindowOut} | ERRORS, by_alias=True)
def current_window(request: HouseholdRequest) -> Status[Window | None]:
    return Status(200, render_use_case(CurrentWindow, request=request))


@router.put(f"{PATH}/{{day}}/{{meal_type}}", response={200: PlannedMealOut} | ERRORS)
def save_planned_meal(
    request: HouseholdRequest, day: date, meal_type: MealType, data: PlannedMealIn
) -> Status[PlannedMealCard | None]:
    meal = render_use_case(
        SavePlannedMeal,
        request=request,
        day=day,
        meal_type=meal_type,
        content=data.content(),
        people=data.people,
    )
    return Status(200, meal)


@router.delete(f"{PATH}/{{day}}/{{meal_type}}", response={204: None} | ERRORS)
def delete_planned_meal(
    request: HouseholdRequest, day: date, meal_type: MealType
) -> Status[None]:
    render_use_case(DeletePlannedMeal, request=request, day=day, meal_type=meal_type)
    return Status(204, None)
