from django.http import HttpRequest
from ninja import Router, Status
from ninja.security import django_auth

from apps.catalog.models import Food
from apps.catalog.use_cases.food_detail import FoodDetail
from apps.catalog.use_cases.search_foods import SearchFoods
from apps.catalog.views.schemas.foods import FoodOut, FoodSummary
from shared.schemas import Message
from shared.use_case_helpers import render_use_case

router = Router(auth=django_auth)


@router.get("/foods", response=list[FoodSummary])
def search_foods(request: HttpRequest, q: str = "") -> list[Food]:
    return render_use_case(SearchFoods, query=q) or []


@router.get("/foods/{food_id}", response={200: FoodOut, 404: Message})
def food_detail(request: HttpRequest, food_id: int) -> Status[Food | None]:
    return Status(200, render_use_case(FoodDetail, food_id=food_id))
