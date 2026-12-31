from typing import Any

from django.db import migrations, models
from django.db.models import F


def portions_to_grams(apps: Any, schema_editor: Any) -> None:
    """Lines in a portion keep their weight, in grams; then the USDA portions go,
    for the curated seed to replace."""
    Portion = apps.get_model("catalog", "Portion")
    for model in (
        apps.get_model("catalog", "RecipeIngredient"),
        apps.get_model("journal", "LogItem"),
    ):
        for portion in Portion.objects.filter(
            id__in=model.objects.filter(unit="portion").values("portion")
        ):
            model.objects.filter(portion=portion).update(
                amount=F("amount") * portion.grams, unit="g", portion=None
            )
    Portion.objects.all().delete()


class Migration(migrations.Migration):
    # Postgres can't alter a table with deferred FK checks pending in the same
    # transaction, so the data moves in a transaction of its own.
    atomic = False

    dependencies = [
        ("catalog", "0004_recipe"),
        ("journal", "0003_log_item_recipe"),
    ]

    operations = [
        migrations.RunPython(portions_to_grams, migrations.RunPython.noop, atomic=True),
        migrations.RemoveConstraint(
            model_name="portion", name="portion_food_description"
        ),
        migrations.AddConstraint(
            model_name="portion",
            constraint=models.UniqueConstraint(
                fields=("food",), name="portion_one_per_food"
            ),
        ),
    ]
