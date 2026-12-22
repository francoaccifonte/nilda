import pytest

from apps.journal.domain.line_unit import LineUnit
from apps.journal.domain.portion import portion_error


@pytest.mark.parametrize(
    ("unit", "portion_id"),
    [(LineUnit.G, None), (LineUnit.KG, None), (LineUnit.PORTION, 1)],
)
def test_a_portion_goes_with_the_portion_unit(
    unit: LineUnit, portion_id: int | None
) -> None:
    assert portion_error(unit, portion_id) is None


def test_the_portion_unit_needs_a_portion() -> None:
    assert portion_error(LineUnit.PORTION, None) == (
        "Portion is required for the portion unit"
    )


@pytest.mark.parametrize("unit", [LineUnit.G, LineUnit.KG])
def test_grams_and_kilograms_take_no_portion(unit: LineUnit) -> None:
    assert portion_error(unit, 1) == "Portion is only allowed with the portion unit"
