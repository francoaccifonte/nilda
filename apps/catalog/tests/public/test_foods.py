import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext

from apps.accounts.models import Household
from apps.accounts.public.dtos import HouseholdDTO
from apps.catalog.models import Food
from apps.catalog.public.dtos import FoodDTO, NutrientsDTO
from apps.catalog.public.foods import nutrients_of, search_foods
from apps.catalog.tests.conftest import MakeFood

pytestmark = pytest.mark.django_db


def dto(household: Household) -> HouseholdDTO:
    return HouseholdDTO(household.id, household.name, household.time_zone)


def test_search_foods_finds_visible_foods_by_name(curated_food: MakeFood) -> None:
    home = Household.objects.create(name="Home")
    tomate = curated_food("Tomate")
    huerta = Food.objects.create(name="Tomate huerta", source="custom", household=home)
    curated_food("Zanahoria")

    assert search_foods(dto(home), "tomate") == [
        FoodDTO(tomate.id, "Tomate"),
        FoodDTO(huerta.id, "Tomate huerta"),
    ]
    assert search_foods(None, "tomate") == [FoodDTO(tomate.id, "Tomate")]


def test_search_foods_with_a_blank_query_finds_nothing(curated_food: MakeFood) -> None:
    curated_food("Tomate")

    assert search_foods(None, " ") == []


def test_nutrients_of_reads_every_food_in_one_query(curated_food: MakeFood) -> None:
    arroz = curated_food("Arroz", kcal=130, protein_g=2.7, carbs_g=28, fat_g=0.3)
    sal = curated_food("Sal", sodium_mg=38758)

    with CaptureQueriesContext(connection) as queries:
        found = nutrients_of(None, [arroz.id, sal.id])

    assert len(queries) == 1
    assert found == {
        arroz.id: NutrientsDTO(
            arroz.id, "Arroz", 130, 2.7, 28, 0.3, None, None, None, None
        ),
        sal.id: NutrientsDTO(
            sal.id, "Sal", None, None, None, None, None, None, None, 38758
        ),
    }


def test_nutrients_of_leaves_out_foods_the_household_cannot_see() -> None:
    home = Household.objects.create(name="Home")
    other = Household.objects.create(name="Other")
    own = Food.objects.create(name="Own", source="custom", household=home)
    theirs = Food.objects.create(name="Theirs", source="custom", household=other)

    assert list(nutrients_of(dto(home), [own.id, theirs.id, 0])) == [own.id]
    assert nutrients_of(dto(home), []) == {}
