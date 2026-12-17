from ninja import Router, Status
from ninja.security import django_auth

from apps.accounts.public.dtos import PlanDefaultsDTO
from apps.accounts.public.tenancy import HouseholdRequest
from apps.accounts.use_cases.plan_defaults_detail import PlanDefaultsDetail
from apps.accounts.use_cases.set_plan_defaults import SetPlanDefaults
from apps.accounts.views.schemas.plan_defaults import (
    PlanDefaultsOut,
    PlanDefaultsUpdate,
)
from shared.schemas import Message
from shared.use_case_helpers import render_use_case

router = Router(auth=django_auth)

PATH = "/households/{household_id}/plan-defaults"


@router.get(PATH, response={200: PlanDefaultsOut, 404: Message})
def plan_defaults(
    request: HouseholdRequest, household_id: int
) -> Status[PlanDefaultsDTO | None]:
    defaults = render_use_case(
        PlanDefaultsDetail, request=request, household_id=household_id
    )
    return Status(200, defaults)


@router.patch(PATH, response={200: PlanDefaultsOut, 404: Message})
def update_plan_defaults(
    request: HouseholdRequest, household_id: int, data: PlanDefaultsUpdate
) -> Status[PlanDefaultsDTO | None]:
    defaults = render_use_case(
        SetPlanDefaults,
        request=request,
        household_id=household_id,
        start_weekday=data.start_weekday,
        length_days=data.length_days,
        meal_types=data.meal_types,
    )
    return Status(200, defaults)
