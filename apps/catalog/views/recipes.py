from ninja import Router, Status
from ninja.security import django_auth

from apps.accounts.public.tenancy import HouseholdRequest
from apps.catalog.domain.recipe_card import RecipeCard
from apps.catalog.use_cases.create_recipe import CreateRecipe
from apps.catalog.use_cases.delete_recipe import DeleteRecipe
from apps.catalog.use_cases.recipe_detail import RecipeDetail
from apps.catalog.use_cases.search_recipes import SearchRecipes
from apps.catalog.use_cases.update_recipe import UpdateRecipe
from apps.catalog.views.schemas.recipes import RecipeIn, RecipeOut, RecipeSummary
from shared.schemas import Message
from shared.use_case_helpers import render_use_case

router = Router(auth=django_auth)

ERRORS = {403: Message, 404: Message, 422: Message}


@router.get("/recipes", response={200: list[RecipeSummary], 403: Message})
def search_recipes(
    request: HouseholdRequest, q: str = "", incomplete: bool | None = None
) -> Status[list[RecipeCard]]:
    recipes = render_use_case(
        SearchRecipes, household=request.household, query=q, incomplete=incomplete
    )
    return Status(200, recipes or [])


@router.post("/recipes", response={201: RecipeOut} | ERRORS)
def create_recipe(
    request: HouseholdRequest, data: RecipeIn
) -> Status[RecipeCard | None]:
    recipe = render_use_case(CreateRecipe, request=request, draft=data.draft())
    return Status(201, recipe)


@router.get("/recipes/{recipe_id}", response={200: RecipeOut} | ERRORS)
def recipe_detail(
    request: HouseholdRequest, recipe_id: int
) -> Status[RecipeCard | None]:
    recipe = render_use_case(
        RecipeDetail, recipe_id=recipe_id, household=request.household
    )
    return Status(200, recipe)


@router.patch("/recipes/{recipe_id}", response={200: RecipeOut} | ERRORS)
def update_recipe(
    request: HouseholdRequest, recipe_id: int, data: RecipeIn
) -> Status[RecipeCard | None]:
    recipe = render_use_case(
        UpdateRecipe, request=request, recipe_id=recipe_id, draft=data.draft()
    )
    return Status(200, recipe)


@router.delete("/recipes/{recipe_id}", response={204: None} | ERRORS)
def delete_recipe(request: HouseholdRequest, recipe_id: int) -> Status[None]:
    render_use_case(DeleteRecipe, request=request, recipe_id=recipe_id)
    return Status(204, None)
