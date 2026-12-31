from pathlib import Path

import pytest
from django.core.management import call_command

from apps.catalog.domain.nutrients import NUTRIENTS
from apps.catalog.management.commands.load_foods import PORTIONS, SEED
from apps.catalog.models import Food, Portion

pytestmark = pytest.mark.django_db

HEADER = "usda_id,name," + ",".join(NUTRIENTS) + "\n"


def seed(tmp_path: Path, *rows: str) -> Path:
    path = tmp_path / "foods.csv"
    path.write_text(HEADER + "".join(f"{row}\n" for row in rows))
    return path


def portions(tmp_path: Path, *rows: str) -> Path:
    path = tmp_path / "portions.csv"
    path.write_text("usda_id,description,grams\n" + "".join(f"{r}\n" for r in rows))
    return path


def test_loads_every_food_of_the_seed_file() -> None:
    call_command("load_foods")

    with SEED.open() as rows:
        assert Food.objects.count() == sum(1 for _ in rows) - 1
    tomate = Food.objects.get(name="Tomate")
    assert (tomate.source, tomate.usda_id, tomate.kcal) == ("usda", 170457, 18)
    with PORTIONS.open() as rows:
        assert Portion.objects.count() == sum(1 for _ in rows) - 1
    palta = Portion.objects.get(food__usda_id=171705)
    assert (palta.description, palta.grams) == ("unidad", 201)


def test_stores_values_per_100_g_and_blanks_as_unknown(tmp_path: Path) -> None:
    call_command(
        "load_foods",
        path=seed(tmp_path, "1,Puré,38,1.65,8.98,,,,,28"),
        portions=portions(tmp_path),
    )

    food = Food.objects.get()
    assert (food.search_name, food.kcal, food.protein_g) == ("pure", 38, 1.65)
    assert food.fat_g is None
    assert food.sodium_mg == 28


def test_loading_again_updates_instead_of_duplicating(tmp_path: Path) -> None:
    call_command(
        "load_foods",
        path=seed(tmp_path, "1,Tomate,18,,,,,,,"),
        portions=portions(tmp_path, "1,1 cup,180"),
    )

    call_command(
        "load_foods",
        path=seed(tmp_path, "1,Tomate perita,20,,,,,,,"),
        portions=portions(tmp_path, "1,unidad,182"),
    )

    food = Food.objects.get()
    assert (food.name, food.search_name, food.kcal) == (
        "Tomate perita",
        "tomate perita",
        20,
    )
    portion = Portion.objects.get()
    assert (portion.food, portion.description, portion.grams) == (food, "unidad", 182)


def test_reports_how_many_foods_it_loaded(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    call_command(
        "load_foods",
        path=seed(tmp_path, "1,A,,,,,,,,", "2,B,,,,,,,,"),
        portions=portions(tmp_path, "1,1 cup,100"),
    )

    assert capsys.readouterr().out == "Loaded 2 foods, 1 portions\n"


def test_a_missing_file_loads_nothing(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        call_command("load_foods", path=tmp_path / "missing.csv")
    with pytest.raises(FileNotFoundError):
        call_command(
            "load_foods",
            path=seed(tmp_path, "1,A,,,,,,,,"),
            portions=tmp_path / "missing.csv",
        )

    assert not Food.objects.exists()


def test_a_portion_of_a_food_not_loaded_is_skipped(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    call_command(
        "load_foods",
        path=seed(tmp_path, "1,A,,,,,,,,"),
        portions=portions(tmp_path, "1,1 cup,100", "2,1 cup,100"),
    )

    assert list(Portion.objects.values_list("food__usda_id", flat=True)) == [1]
    assert capsys.readouterr().out == "Loaded 1 foods, 1 portions\n"


def test_a_smaller_seed_loads_with_the_default_portions(tmp_path: Path) -> None:
    call_command("load_foods", path=seed(tmp_path, "171287,Huevo,,,,,,,,"))

    assert Portion.objects.filter(food__usda_id=171287).exists()
    assert not Portion.objects.exclude(food__usda_id=171287).exists()
