from pathlib import Path

import pytest
from django.core.management import call_command

from apps.catalog.domain.nutrients import NUTRIENTS
from apps.catalog.management.commands.load_foods import SEED
from apps.catalog.models import Food

pytestmark = pytest.mark.django_db

HEADER = "usda_id,name," + ",".join(NUTRIENTS) + "\n"


def seed(tmp_path: Path, *rows: str) -> Path:
    path = tmp_path / "foods.csv"
    path.write_text(HEADER + "".join(f"{row}\n" for row in rows))
    return path


def test_loads_every_food_of_the_seed_file() -> None:
    call_command("load_foods")

    with SEED.open() as rows:
        assert Food.objects.count() == sum(1 for _ in rows) - 1
    tomate = Food.objects.get(name="Tomate")
    assert (tomate.source, tomate.usda_id, tomate.kcal) == ("usda", 170457, 18)


def test_stores_values_per_100_g_and_blanks_as_unknown(tmp_path: Path) -> None:
    call_command("load_foods", path=seed(tmp_path, "1,Puré,38,1.65,8.98,,,,,28"))

    food = Food.objects.get()
    assert (food.search_name, food.kcal, food.protein_g) == ("pure", 38, 1.65)
    assert food.fat_g is None
    assert food.sodium_mg == 28


def test_loading_again_updates_instead_of_duplicating(tmp_path: Path) -> None:
    call_command("load_foods", path=seed(tmp_path, "1,Tomate,18,,,,,,,"))

    call_command("load_foods", path=seed(tmp_path, "1,Tomate perita,20,,,,,,,"))

    food = Food.objects.get()
    assert (food.name, food.search_name, food.kcal) == (
        "Tomate perita",
        "tomate perita",
        20,
    )


def test_reports_how_many_foods_it_loaded(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    call_command("load_foods", path=seed(tmp_path, "1,A,,,,,,,,", "2,B,,,,,,,,"))

    assert capsys.readouterr().out == "Loaded 2 foods\n"


def test_a_missing_file_loads_nothing(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        call_command("load_foods", path=tmp_path / "missing.csv")

    assert not Food.objects.exists()
