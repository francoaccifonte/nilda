import pytest

from apps.journal.domain.amount import amount_error


@pytest.mark.parametrize("grams", [0.5, 200])
def test_a_positive_amount_is_valid(grams: float) -> None:
    assert amount_error(grams) is None


@pytest.mark.parametrize("grams", [0, -1])
def test_the_amount_must_be_positive(grams: float) -> None:
    assert amount_error(grams) == "Amount must be more than 0"


@pytest.mark.parametrize("grams", [float("inf"), float("-inf"), float("nan")])
def test_the_amount_must_be_finite(grams: float) -> None:
    assert amount_error(grams) == "Amount must be a finite number"
