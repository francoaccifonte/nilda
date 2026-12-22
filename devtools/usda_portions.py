"""Write the portions of the seeded foods from USDA's SR Legacy `food_portion.csv`.

Usage: `uv run python -m devtools.usda_portions <food_portion.csv>`, with the file from
https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_sr_legacy_food_csv_2018-04.zip
(not committed). A portion's description is USDA's amount and measure as written
("1 large", "0.5 cup, chopped") and its grams are the weight of that whole amount.
"""

import csv
import sys
from pathlib import Path

SEED = Path(__file__).resolve().parents[1] / "apps" / "catalog" / "seed"


def portions(
    usda_rows: list[dict[str, str]], usda_ids: set[str]
) -> list[dict[str, str]]:
    """The portions of `usda_ids`, by food then USDA's order; a repeated description
    keeps its first weight."""
    rows = sorted(
        (row for row in usda_rows if row["fdc_id"] in usda_ids),
        key=lambda row: (int(row["fdc_id"]), int(row["seq_num"])),
    )
    found: dict[tuple[str, str], dict[str, str]] = {}
    for row in rows:
        description = f"{float(row['amount']):g} {row['modifier']}"
        found.setdefault(
            (row["fdc_id"], description),
            {
                "usda_id": row["fdc_id"],
                "description": description,
                "grams": row["gram_weight"],
            },
        )
    return list(found.values())


def write_portions(food_portion: Path, seed: Path = SEED) -> int:
    with (seed / "foods.csv").open(newline="") as foods:
        usda_ids = {row["usda_id"] for row in csv.DictReader(foods)}
    with food_portion.open(newline="") as usda:
        found = portions(list(csv.DictReader(usda)), usda_ids)
    with (seed / "portions.csv").open("w", newline="") as out:
        writer = csv.DictWriter(
            out, ["usda_id", "description", "grams"], lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(found)
    return len(found)


if __name__ == "__main__":
    print(f"Wrote {write_portions(Path(sys.argv[1]))} portions")
