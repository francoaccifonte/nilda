from collections.abc import Callable
from typing import Any

import pytest

from apps.catalog.models import Food

MakeFood = Callable[..., Food]


@pytest.fixture
def curated_food(db: None) -> MakeFood:
    """Saves a curated food; USDA ids count up from 1."""
    ids = iter(range(1, 1000))

    def make(name: str, **fields: Any) -> Food:
        return Food.objects.create(
            name=name, source=Food.Source.USDA, usda_id=next(ids), **fields
        )

    return make
