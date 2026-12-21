from ninja import Router, Status
from ninja.security import django_auth

from apps.accounts.public.tenancy import HouseholdRequest
from apps.catalog.models import Food
from apps.catalog.use_cases.create_custom_food import CreateCustomFood
from apps.catalog.use_cases.food_detail import FoodDetail
from apps.catalog.use_cases.search_foods import SearchFoods
from apps.catalog.use_cases.update_custom_food import UpdateCustomFood
from apps.catalog.views.schemas.foods import FoodIn, FoodOut, FoodSummary, Nutrients
from shared.schemas import Message
from shared.use_case_helpers import render_use_case

router = Router(auth=django_auth)

ERRORS = {403: Message, 404: Message, 422: Message}


def _nutrients(data: FoodIn) -> dict[str, float | None]:
    return data.model_dump(include=set(Nutrients.model_fields))


@router.get("/foods", response=list[FoodSummary])
def search_foods(request: HouseholdRequest, q: str = "") -> list[Food]:
    foods = render_use_case(SearchFoods, query=q, household=request.household)
    return foods or []


@router.post("/foods", response={201: FoodOut} | ERRORS)
def create_food(request: HouseholdRequest, data: FoodIn) -> Status[Food | None]:
    food = render_use_case(
        CreateCustomFood,
        request=request,
        name=data.name,
        grams=data.grams,
        nutrients=_nutrients(data),
    )
    return Status(201, food)


@router.get("/foods/{food_id}", response={200: FoodOut, 404: Message})
def food_detail(request: HouseholdRequest, food_id: int) -> Status[Food | None]:
    food = render_use_case(FoodDetail, food_id=food_id, household=request.household)
    return Status(200, food)


@router.patch("/foods/{food_id}", response={200: FoodOut} | ERRORS)
def update_food(
    request: HouseholdRequest, food_id: int, data: FoodIn
) -> Status[Food | None]:
    food = render_use_case(
        UpdateCustomFood,
        request=request,
        food_id=food_id,
        name=data.name,
        grams=data.grams,
        nutrients=_nutrients(data),
    )
    return Status(200, food)
