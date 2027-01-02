from typing import Any

from django.db import migrations
from django.db.models import F


def portions_to_grams(apps: Any, schema_editor: Any) -> None:
    """Log lines in a portion keep their weight, in grams, before catalog deletes the
    USDA portions."""
    Portion = apps.get_model("catalog", "Portion")
    LogItem = apps.get_model("journal", "LogItem")
    for portion in Portion.objects.filter(
        id__in=LogItem.objects.filter(unit="portion").values("portion")
    ):
        LogItem.objects.filter(portion=portion).update(
            amount=F("amount") * portion.grams, unit="g", portion=None
        )


class Migration(migrations.Migration):
    dependencies = [
        ("catalog", "0004_recipe"),
        ("journal", "0003_log_item_recipe"),
    ]

    operations = [migrations.RunPython(portions_to_grams, migrations.RunPython.noop)]
