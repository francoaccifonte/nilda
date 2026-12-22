import pytest
from pydantic import ValidationError

from apps.journal.views.schemas.log import LogItemUpdate


def test_an_update_keeps_only_the_fields_given() -> None:
    update = LogItemUpdate.model_validate({"amount": 80, "ate_at": None})

    assert update.model_dump(exclude_unset=True) == {"amount": 80, "ate_at": None}


@pytest.mark.parametrize("field", ["food_id", "amount", "meal_type"])
def test_only_the_time_eaten_can_be_cleared(field: str) -> None:
    with pytest.raises(ValidationError, match="can't be null"):
        LogItemUpdate.model_validate({field: None})
