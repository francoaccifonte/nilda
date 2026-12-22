import pytest

from apps.catalog.domain.food_label import label_errors, per_100_g


def test_a_named_label_with_positive_grams_is_valid() -> None:
    assert label_errors("Alfajor", 30, {"kcal": 120, "fat_g": None}) == []


@pytest.mark.parametrize(
    ("name", "grams", "nutrients", "error"),
    [
        ("  ", 30, {}, "Name is required"),
        ("Alfajor", 0, {}, "Grams must be more than 0"),
        ("Alfajor", -5, {}, "Grams must be more than 0"),
        ("Alfajor", 30, {"kcal": -1}, "Nutrients can't be negative"),
        ("a" * 201, 30, {}, "Name can't be longer than 200 characters"),
        ("Alfajor", float("nan"), {}, "Grams must be a finite number"),
        ("Alfajor", float("inf"), {}, "Grams must be a finite number"),
        ("Alfajor", 30, {"kcal": float("nan")}, "Nutrients must be finite numbers"),
        ("Alfajor", 30, {"kcal": float("-inf")}, "Nutrients must be finite numbers"),
        ("Alfajor", 1e-300, {"kcal": 1e10}, "Nutrients must be finite numbers"),
    ],
)
def test_an_invalid_label_says_why(
    name: str, grams: float, nutrients: dict[str, float | None], error: str
) -> None:
    assert label_errors(name, grams, nutrients) == [error]


def test_a_name_of_200_characters_is_valid() -> None:
    assert label_errors("a" * 200, 30, {}) == []


def test_reports_every_problem() -> None:
    assert len(label_errors("", 0, {"kcal": -1})) == 3


def test_scales_a_serving_to_100_g() -> None:
    assert per_100_g(120, 30) == 400
    assert per_100_g(5, 100) == 5


def test_unknown_stays_unknown() -> None:
    assert per_100_g(None, 30) is None
