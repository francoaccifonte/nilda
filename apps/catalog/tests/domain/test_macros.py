from apps.catalog.domain.macros import sum_known


def test_sums_the_known_values() -> None:
    assert sum_known([1, None, 2.5]) == 3.5


def test_is_unknown_when_no_value_is_known() -> None:
    assert sum_known([None, None]) is None


def test_nothing_sums_to_zero() -> None:
    assert sum_known([]) == 0
