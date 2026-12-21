import pytest

from apps.accounts.models import Household
from apps.accounts.public.dtos import HouseholdDTO
from apps.catalog.models import Food
from apps.catalog.tests.conftest import MakeFood
from apps.catalog.use_cases.search_foods import LIMIT, SearchFoods

pytestmark = pytest.mark.django_db


def names(query: str, household: HouseholdDTO | None = None) -> list[str]:
    result = SearchFoods.perform_or_raise(query=query, household=household).result
    assert result is not None
    return [food.name for food in result]


def test_matches_every_word_in_any_order(curated_food: MakeFood) -> None:
    curated_food("Pechuga de pollo, cruda")
    curated_food("Pechuga de pavo, cruda")
    curated_food("Muslo de pollo, crudo")

    assert names("pollo pechuga") == ["Pechuga de pollo, cruda"]
    assert names("pechuga") == ["Pechuga de pavo, cruda", "Pechuga de pollo, cruda"]


def test_ignores_case_and_accents(curated_food: MakeFood) -> None:
    curated_food("Puré de tomate")

    assert names("PURE") == ["Puré de tomate"]
    assert names("puré") == ["Puré de tomate"]


def test_matches_part_of_a_word(curated_food: MakeFood) -> None:
    curated_food("Zanahoria")

    assert names("zanah") == ["Zanahoria"]


@pytest.mark.parametrize("query", ["", "   "])
def test_a_blank_query_finds_nothing(curated_food: MakeFood, query: str) -> None:
    curated_food("Tomate")

    assert names(query) == []


def test_finds_nothing_without_a_match(curated_food: MakeFood) -> None:
    curated_food("Tomate")

    assert names("pechuga") == []


def test_finds_the_households_custom_foods_only(curated_food: MakeFood) -> None:
    home = Household.objects.create(name="Home")
    other = Household.objects.create(name="Other")
    curated_food("Tomate")
    Food.objects.create(name="Tomate de la huerta", source="custom", household=home)
    Food.objects.create(name="Tomate seco", source="custom", household=other)

    found = names("tomate", HouseholdDTO(home.id, home.name, home.time_zone))

    assert found == ["Tomate", "Tomate de la huerta"]
    assert names("tomate") == ["Tomate"]


def test_returns_at_most_the_limit(curated_food: MakeFood) -> None:
    for number in range(LIMIT + 1):
        curated_food(f"Queso {number:02}")

    assert len(names("queso")) == LIMIT
