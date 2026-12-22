import pytest
from django.db import IntegrityError

from apps.catalog.models import Food, Portion

pytestmark = pytest.mark.django_db


@pytest.fixture
def huevo() -> Food:
    return Food.objects.create(name="Huevo", source="usda", usda_id=1)


def test_a_food_lists_its_portions(huevo: Food) -> None:
    large = Portion.objects.create(food=huevo, description="1 large", grams=50)

    assert list(huevo.portions.all()) == [large]
    assert str(large) == "1 large (50 g)"


def test_a_description_is_stored_once_per_food(huevo: Food) -> None:
    Portion.objects.create(food=huevo, description="1 large", grams=50)

    with pytest.raises(IntegrityError):
        Portion.objects.create(food=huevo, description="1 large", grams=56)


@pytest.mark.parametrize("grams", [0, -1, float("inf"), float("nan")])
def test_rejects_unstorable_weights(huevo: Food, grams: float) -> None:
    with pytest.raises(IntegrityError):
        Portion.objects.create(food=huevo, description="1 large", grams=grams)
