import pytest

from apps.catalog.public.units import Unit
from apps.journal.domain.portion import portion_error


@pytest.mark.parametrize(
    ("unit", "portion_id"), [(Unit.G, None), (Unit.KG, None), (Unit.PORTION, 1)]
)
def test_a_portion_goes_with_the_portion_unit(
    unit: Unit, portion_id: int | None
) -> None:
    assert portion_error(unit, portion_id) is None


def test_the_portion_unit_needs_a_portion() -> None:
    assert portion_error(Unit.PORTION, None) == (
        "Portion is required for the portion unit"
    )


@pytest.mark.parametrize("unit", [Unit.G, Unit.KG])
def test_grams_and_kilograms_take_no_portion(unit: Unit) -> None:
    assert portion_error(unit, 1) == "Portion is only allowed with the portion unit"
