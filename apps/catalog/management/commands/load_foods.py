import csv
from pathlib import Path
from typing import Any

from django.core.management.base import BaseCommand, CommandParser

from apps.catalog.domain.nutrients import NUTRIENTS
from apps.catalog.domain.search_text import search_text
from apps.catalog.models import Food, Portion

SEED = Path(__file__).resolve().parents[2] / "seed" / "foods.csv"
PORTIONS = SEED.with_name("portions.csv")


class Command(BaseCommand):
    help = "Adds the curated foods of the seed file and updates the ones loaded before."

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument("--path", type=Path, default=SEED)
        parser.add_argument("--portions", type=Path, default=PORTIONS)

    def handle(self, *args: Any, path: Path, portions: Path, **options: Any) -> None:
        with path.open(newline="") as seed:
            foods = [_food(row) for row in csv.DictReader(seed)]
        with portions.open(newline="") as seed:
            portion_rows = list(csv.DictReader(seed))
        # One upsert: Food.save is skipped, so search_name is set in _food.
        Food.objects.bulk_create(
            foods,
            update_conflicts=True,
            unique_fields=["usda_id"],
            update_fields=["name", "search_name", *NUTRIENTS],
        )
        food_ids = dict(
            Food.objects.filter(usda_id__isnull=False).values_list("usda_id", "id")
        )
        # A portion of a food not loaded, as with a smaller --path, is skipped.
        loaded = [
            _portion(row, food_ids)
            for row in portion_rows
            if int(row["usda_id"]) in food_ids
        ]
        Portion.objects.bulk_create(
            loaded,
            update_conflicts=True,
            unique_fields=["food", "description"],
            update_fields=["grams"],
        )
        self.stdout.write(f"Loaded {len(foods)} foods, {len(loaded)} portions")


def _food(row: dict[str, str]) -> Food:
    return Food(
        name=row["name"],
        search_name=search_text(row["name"]),
        source=Food.Source.USDA,
        usda_id=int(row["usda_id"]),
        **{
            nutrient: float(row[nutrient]) if row[nutrient] else None
            for nutrient in NUTRIENTS
        },
    )


def _portion(row: dict[str, str], food_ids: dict[int | None, int]) -> Portion:
    return Portion(
        food_id=food_ids[int(row["usda_id"])],
        description=row["description"],
        grams=float(row["grams"]),
    )
