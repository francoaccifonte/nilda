import pytest

from apps.accounts.models import Household
from apps.catalog.tests.conftest import MakeRecipe, member_request
from apps.catalog.use_cases.delete_recipe import DeleteRecipe
from shared.use_case_errrors_mixin import ForbiddenError, NotFoundError

pytestmark = pytest.mark.django_db


def test_marks_the_recipe_deleted_and_keeps_it(recipe: MakeRecipe) -> None:
    home = Household.objects.create(name="Home")
    tarta = recipe(home, "Tarta")

    DeleteRecipe.perform_or_raise(request=member_request(home), recipe_id=tarta.id)

    tarta.refresh_from_db()
    assert tarta.deleted_at is not None


def test_a_deleted_recipe_is_not_found_again(recipe: MakeRecipe) -> None:
    home = Household.objects.create(name="Home")
    tarta = recipe(home, "Tarta")
    DeleteRecipe.perform_or_raise(request=member_request(home), recipe_id=tarta.id)

    [error] = DeleteRecipe.perform(
        request=member_request(home), recipe_id=tarta.id
    ).errors

    assert isinstance(error, NotFoundError)


def test_another_households_recipe_is_not_found(recipe: MakeRecipe) -> None:
    home = Household.objects.create(name="Home")
    tarta = recipe(Household.objects.create(name="Other"), "Tarta")

    [error] = DeleteRecipe.perform(
        request=member_request(home), recipe_id=tarta.id
    ).errors

    assert isinstance(error, NotFoundError)
    tarta.refresh_from_db()
    assert tarta.deleted_at is None


def test_needs_a_household() -> None:
    [error] = DeleteRecipe.perform(request=member_request(None), recipe_id=1).errors

    assert isinstance(error, ForbiddenError)
