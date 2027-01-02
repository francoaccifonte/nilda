from datetime import date

from apps.accounts.public.meal_types import MealType
from apps.catalog.public.units import Unit
from apps.planning.domain.leftovers import LeftoverTarget, Slot
from apps.planning.domain.meal_content import MealContent
from apps.planning.views.schemas.planned_meals import (
    LeftoversIn,
    PlannedMealIn,
    WindowOut,
)


def test_a_foods_unit_defaults_to_grams() -> None:
    body = PlannedMealIn.model_validate({"food_id": 1, "amount": 300})

    assert body.content() == MealContent(food_id=1, amount=300, unit=Unit.G)


def test_other_meals_have_no_unit() -> None:
    body = PlannedMealIn.model_validate({"recipe_id": 1, "people": 3})

    assert body.content() == MealContent(recipe_id=1)
    assert body.people == 3


def test_a_window_answers_from_and_to() -> None:
    window = WindowOut(
        start=date(2026, 12, 20), end=date(2026, 12, 26), meal_types=[], empty=0
    )

    assert window.model_dump(by_alias=True)["from"] == date(2026, 12, 20)
    assert window.model_dump(by_alias=True)["to"] == date(2026, 12, 26)


def test_leftover_targets_carry_their_people() -> None:
    body = LeftoversIn.model_validate(
        {
            "targets": [
                {"date": "2026-12-22", "meal_type": "lunch"},
                {"date": "2026-12-23", "meal_type": "dinner", "people": 3},
            ]
        }
    )

    assert body.leftover_targets() == [
        LeftoverTarget(Slot(date(2026, 12, 22), MealType.LUNCH)),
        LeftoverTarget(Slot(date(2026, 12, 23), MealType.DINNER), 3),
    ]
