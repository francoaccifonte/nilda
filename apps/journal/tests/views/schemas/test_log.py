import pytest
from pydantic import ValidationError

from apps.journal.views.schemas.log import LogItemUpdate


def test_an_update_keeps_only_the_fields_given() -> None:
    update = LogItemUpdate.model_validate({"amount": 80, "ate_at": None})

    assert update.model_dump(exclude_unset=True) == {"amount": 80, "ate_at": None}


def test_an_update_can_clear_the_portion() -> None:
    update = LogItemUpdate.model_validate({"unit": "g", "portion_id": None})

    assert update.model_dump(exclude_unset=True) == {"unit": "g", "portion_id": None}


@pytest.mark.parametrize("field", ["food_id", "amount", "unit", "meal_type"])
def test_only_the_time_eaten_and_the_portion_can_be_cleared(field: str) -> None:
    with pytest.raises(ValidationError, match="can't be null"):
        LogItemUpdate.model_validate({field: None})
