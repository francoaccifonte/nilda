from datetime import date
from importlib import import_module

import pytest
from django.apps import apps

from apps.accounts.models import Household, User
from apps.catalog.models import Food, Portion
from apps.journal.models import LogItem

pytestmark = pytest.mark.django_db

migration = import_module("apps.journal.migrations.0004_log_item_portions_to_grams")


def test_log_lines_in_a_portion_move_to_its_grams() -> None:
    home = Household.objects.create(name="Home")
    ana = User.objects.create_user(email="ana@example.com", password="x")
    huevo = Food.objects.create(name="Huevo", source="usda", usda_id=1)
    large = Portion.objects.create(food=huevo, description="1 large", grams=50)

    def line(**fields: object) -> LogItem:
        return LogItem.objects.create(
            user=ana,
            household=home,
            date=date(2026, 12, 31),
            meal_type="lunch",
            food=huevo,
            **fields,
        )

    in_portion = line(amount=2, unit="portion", portion=large)
    in_grams = line(amount=30, unit="g")

    migration.portions_to_grams(apps, None)

    in_portion.refresh_from_db()
    in_grams.refresh_from_db()
    assert (in_portion.amount, in_portion.unit, in_portion.portion) == (100, "g", None)
    assert (in_grams.amount, in_grams.unit) == (30, "g")
    assert Portion.objects.exists()
