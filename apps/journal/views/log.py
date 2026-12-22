from datetime import date
from typing import cast

from ninja import Router, Status
from ninja.security import django_auth

from apps.accounts.public.tenancy import HouseholdRequest
from apps.journal.domain.day import Day
from apps.journal.use_cases.add_log_item import AddLogItem
from apps.journal.use_cases.day_log import DayLog
from apps.journal.use_cases.delete_log_item import DeleteLogItem
from apps.journal.use_cases.update_log_item import LogItemChanges, UpdateLogItem
from apps.journal.views.schemas.log import DayOut, LogItemIn, LogItemUpdate
from shared.schemas import Message
from shared.use_case_helpers import render_use_case

router = Router(auth=django_auth)

RESPONSES = {200: DayOut, 403: Message, 404: Message, 422: Message}


@router.get("/log/{day}", response=RESPONSES)
def day_log(request: HouseholdRequest, day: date) -> Status[Day | None]:
    return Status(200, render_use_case(DayLog, request=request, day=day))


@router.post("/log/{day}/items", response=RESPONSES)
def add_log_item(
    request: HouseholdRequest, day: date, data: LogItemIn
) -> Status[Day | None]:
    log = render_use_case(
        AddLogItem,
        request=request,
        day=day,
        meal_type=data.meal_type,
        food_id=data.food_id,
        recipe_id=data.recipe_id,
        amount=data.amount,
        unit=data.unit,
        portion_id=data.portion_id,
        ate_at=data.ate_at,
    )
    return Status(200, log)


@router.patch("/log/items/{item_id}", response=RESPONSES)
def update_log_item(
    request: HouseholdRequest, item_id: int, data: LogItemUpdate
) -> Status[Day | None]:
    changes = cast(LogItemChanges, data.model_dump(exclude_unset=True))
    log = render_use_case(
        UpdateLogItem, request=request, item_id=item_id, changes=changes
    )
    return Status(200, log)


@router.delete("/log/items/{item_id}", response=RESPONSES)
def delete_log_item(request: HouseholdRequest, item_id: int) -> Status[Day | None]:
    log = render_use_case(DeleteLogItem, request=request, item_id=item_id)
    return Status(200, log)
