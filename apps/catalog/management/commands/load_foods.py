import csv
from pathlib import Path
from typing import Any

from django.core.management.base import BaseCommand, CommandParser

from apps.catalog.domain.nutrients import NUTRIENTS
from apps.catalog.domain.search_text import search_text
from apps.catalog.models import Food

SEED = Path(__file__).resolve().parents[2] / "seed" / "foods.csv"


class Command(BaseCommand):
    help = "Adds the curated foods of the seed file and updates the ones loaded before."

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument("--path", type=Path, default=SEED)

    def handle(self, *args: Any, path: Path, **options: Any) -> None:
        with path.open(newline="") as seed:
            foods = [_food(row) for row in csv.DictReader(seed)]
        # One upsert: Food.save is skipped, so search_name is set in _food.
        Food.objects.bulk_create(
            foods,
            update_conflicts=True,
            unique_fields=["usda_id"],
            update_fields=["name", "search_name", *NUTRIENTS],
        )
        self.stdout.write(f"Loaded {len(foods)} foods")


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
