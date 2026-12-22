from pathlib import Path

import pytest

from devtools.usda_portions import portions, write_portions

HEADER = "id,fdc_id,seq_num,amount,measure_unit_id,portion_description,modifier,"
HEADER += "gram_weight,data_points,footnote,min_year_acquired\n"


def usda(
    fdc_id: str, seq: str, amount: str, modifier: str, grams: str
) -> dict[str, str]:
    return {
        "fdc_id": fdc_id,
        "seq_num": seq,
        "amount": amount,
        "modifier": modifier,
        "gram_weight": grams,
    }


def test_describes_a_portion_by_its_amount_and_measure() -> None:
    rows = [usda("1", "1", "1", "large", "50"), usda("1", "2", "0.5", "cup", "122")]

    assert portions(rows, {"1"}) == [
        {"usda_id": "1", "description": "1 large", "grams": "50"},
        {"usda_id": "1", "description": "0.5 cup", "grams": "122"},
    ]


def test_keeps_only_seeded_foods_in_usda_order() -> None:
    rows = [
        usda("10", "2", "1", "slice", "25"),
        usda("9", "1", "1", "cup", "240"),
        usda("10", "1", "1", "cup", "45"),
        usda("11", "1", "1", "cup", "100"),
    ]

    found = portions(rows, {"9", "10"})

    assert [(p["usda_id"], p["description"]) for p in found] == [
        ("9", "1 cup"),
        ("10", "1 cup"),
        ("10", "1 slice"),
    ]


def test_a_repeated_description_keeps_its_first_weight() -> None:
    rows = [usda("1", "3", "1", "oz", "28.35"), usda("1", "1", "1", "oz", "28")]

    assert portions(rows, {"1"}) == [
        {"usda_id": "1", "description": "1 oz", "grams": "28"}
    ]


def test_writes_the_seed_file(tmp_path: Path) -> None:
    (tmp_path / "foods.csv").write_text("usda_id,name\n1,Huevo\n")
    food_portion = tmp_path / "food_portion.csv"
    food_portion.write_text(
        HEADER + '"1","1","1","1","9999","","large","50","","",""\n'
        '"2","2","1","1","9999","","cup","240","","",""\n'
    )

    assert write_portions(food_portion, tmp_path) == 1
    assert (tmp_path / "portions.csv").read_text() == (
        "usda_id,description,grams\n1,1 large,50\n"
    )


def test_a_missing_usda_file_writes_nothing(tmp_path: Path) -> None:
    (tmp_path / "foods.csv").write_text("usda_id,name\n1,Huevo\n")

    with pytest.raises(FileNotFoundError):
        write_portions(tmp_path / "missing.csv", tmp_path)

    assert not (tmp_path / "portions.csv").exists()
