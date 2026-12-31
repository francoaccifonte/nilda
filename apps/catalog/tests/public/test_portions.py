import pytest

from apps.catalog.domain.quantity import Unit
from apps.catalog.models import Food, Portion
from apps.catalog.public.dtos import PortionDTO
from apps.catalog.public.portions import grams_of, portions_of
from apps.catalog.tests.conftest import MakeFood

pytestmark = pytest.mark.django_db


@pytest.fixture
def huevo(curated_food: MakeFood) -> Food:
    return curated_food("Huevo")


def test_portions_of_lists_the_foods_portion(
    huevo: Food, curated_food: MakeFood
) -> None:
    unidad = Portion.objects.create(food=huevo, description="unidad", grams=50)
    Portion.objects.create(food=curated_food("Palta"), description="unidad", grams=201)

    assert portions_of(huevo.id) == [PortionDTO(unidad.id, "unidad", 50)]


def test_portions_of_a_food_without_portions_is_empty(huevo: Food) -> None:
    assert portions_of(huevo.id) == []


@pytest.mark.parametrize(
    ("unit", "amount", "grams"),
    [(Unit.G, 150, 150), (Unit.KG, 0.2, 200), (Unit.PORTION, 2, 100)],
)
def test_grams_of_converts_every_unit(
    huevo: Food, unit: Unit, amount: float, grams: float
) -> None:
    large = Portion.objects.create(food=huevo, description="1 large", grams=50)
    portion_id = large.id if unit is Unit.PORTION else None

    assert grams_of(huevo.id, unit, amount, portion_id) == pytest.approx(grams)


def test_grams_of_a_portion_of_another_food_is_none(
    huevo: Food, curated_food: MakeFood
) -> None:
    cup = Portion.objects.create(
        food=curated_food("Leche"), description="1 cup", grams=244
    )

    assert grams_of(huevo.id, Unit.PORTION, 1, cup.id) is None
    assert grams_of(huevo.id, Unit.PORTION, 1, 0) is None
    assert grams_of(huevo.id, Unit.PORTION, 1, None) is None
