import pytest

from apps.catalog.domain.quantity import Quantity, Unit


@pytest.mark.parametrize(
    ("quantity", "grams"),
    [
        (Quantity(150, Unit.G), 150),
        (Quantity(0.25, Unit.KG), 250),
        (Quantity(2, Unit.PORTION, portion_grams=50), 100),
        (Quantity(0.5, Unit.PORTION, portion_grams=243), 121.5),
    ],
)
def test_converts_every_unit_to_grams(quantity: Quantity, grams: float) -> None:
    assert quantity.grams == grams


def test_a_portion_needs_its_weight() -> None:
    with pytest.raises(AssertionError):
        _ = Quantity(2, Unit.PORTION).grams
