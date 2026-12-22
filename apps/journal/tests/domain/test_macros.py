from apps.journal.domain.macros import Macros, eaten, eaten_servings, total

ARROZ = {"kcal": 130, "protein_g": 2.5, "carbs_g": 28, "fat_g": 0.25}


def test_eaten_scales_the_values_per_100_g() -> None:
    assert eaten(ARROZ | {"fiber_g": 0.4}, 200) == Macros(
        kcal=260, protein_g=5, carbs_g=56, fat_g=0.5, incomplete=False
    )


def test_eaten_keeps_unknown_values_unknown() -> None:
    assert eaten(ARROZ | {"fat_g": None}, 50) == Macros(
        65, 1.25, 14, None, incomplete=True
    )


def test_total_sums_the_known_values_only() -> None:
    parts = [Macros(100, 1, None, 2, False), Macros(50, None, None, 1, True)]

    assert total(parts) == Macros(150, 1, None, 3, incomplete=True)


def test_total_of_nothing_is_zero_and_complete() -> None:
    assert total([]) == Macros(0, 0, 0, 0, incomplete=False)


def test_eaten_servings_scales_the_values_per_serving() -> None:
    assert eaten_servings(ARROZ, 1.5, incomplete=False) == Macros(
        195, 3.75, 42, 0.375, incomplete=False
    )


def test_eaten_servings_of_an_incomplete_recipe_is_incomplete() -> None:
    assert eaten_servings(ARROZ, 1, incomplete=True).incomplete
    assert eaten_servings(ARROZ | {"kcal": None}, 1, incomplete=False) == Macros(
        None, 2.5, 28, 0.25, incomplete=True
    )
