from datetime import date
from typing import Any

import pytest
from django.core.exceptions import ValidationError

from apps.accounts.models import Household
from apps.accounts.public.meal_types import MealType
from apps.catalog.models import Recipe
from apps.planning.domain.leftovers import LeftoverTarget, Slot
from apps.planning.models import PlannedMeal
from apps.planning.tests.conftest import DAY, MakeMeal, member_request
from apps.planning.use_cases.save_leftovers import SaveLeftovers
from shared.use_case_errrors_mixin import ForbiddenError, NotFoundError

pytestmark = pytest.mark.django_db

THURSDAY = date(2026, 12, 24)
LUNCH = Slot(THURSDAY, MealType.LUNCH)
DINNER = Slot(THURSDAY, MealType.DINNER)


def save(household: Household | None, *targets: LeftoverTarget) -> Any:
    return SaveLeftovers.perform(
        request=member_request(household),
        day=DAY,
        meal_type=MealType.DINNER,
        targets=targets,
    )


@pytest.fixture
def source(meal: MakeMeal, home: Household, tarta: Recipe) -> PlannedMeal:
    return meal(home, recipe=tarta, note="", people=2)


def test_cooks_extra_for_later_slots(source: PlannedMeal) -> None:
    cards = save(
        source.household, LeftoverTarget(DINNER), LeftoverTarget(LUNCH, 3)
    ).result

    cooked, lunch, dinner = cards
    assert cooked.cooked_servings == 7
    assert (lunch.meal_type, lunch.people, lunch.recipe.name) == ("lunch", 3, "Tarta")
    assert (dinner.people, dinner.leftover_of) == (2, Slot(DAY, MealType.DINNER))


def test_replaces_the_set_and_keeps_an_existing_leftovers_people(
    meal: MakeMeal, source: PlannedMeal
) -> None:
    home = source.household
    meal(home, date=THURSDAY, meal_type="lunch", people=5, leftover_of=source)
    meal(home, date=THURSDAY, meal_type="dinner", leftover_of=source, note="")

    cooked, lunch = save(home, LeftoverTarget(LUNCH)).result

    assert (cooked.cooked_servings, lunch.people, lunch.note) == (7, 5, "Asado")
    assert PlannedMeal.objects.count() == 2


def test_no_targets_removes_them_all(meal: MakeMeal, source: PlannedMeal) -> None:
    meal(source.household, date=THURSDAY, leftover_of=source, note="")

    [cooked] = save(source.household).result

    assert cooked.cooked_servings == 2
    assert list(PlannedMeal.objects.all()) == [source]


def test_another_households_slot_doesnt_block(
    meal: MakeMeal, source: PlannedMeal, other: Household
) -> None:
    meal(other, date=THURSDAY, meal_type="lunch")

    assert save(source.household, LeftoverTarget(LUNCH)).is_valid()


@pytest.mark.parametrize(
    ("targets", "error"),
    [
        (
            [LeftoverTarget(Slot(DAY, MealType.LUNCH))],
            "Leftovers must be in later slots",
        ),
        ([LeftoverTarget(LUNCH, 0)], "People must be at least 1"),
        ([LeftoverTarget(LUNCH)] * 2, "Each target slot can be listed once"),
        ([LeftoverTarget(DINNER)], "The slot already has a meal"),
    ],
)
def test_rejects_targets(
    meal: MakeMeal,
    source: PlannedMeal,
    targets: list[LeftoverTarget],
    error: str,
) -> None:
    meal(source.household, date=THURSDAY)

    [failure] = save(source.household, *targets).errors

    assert isinstance(failure, ValidationError)
    assert failure.messages == [error]
    assert PlannedMeal.objects.filter(leftover_of=source).count() == 0


def test_another_sources_leftover_is_a_planned_slot(
    meal: MakeMeal, source: PlannedMeal, tarta: Recipe
) -> None:
    home = source.household
    lunch = meal(home, date="2026-12-22", recipe=tarta, note="")
    meal(home, date=THURSDAY, meal_type="lunch", leftover_of=lunch, note="")

    [error] = save(home, LeftoverTarget(LUNCH)).errors

    assert error.messages == ["The slot already has a meal"]


def test_only_a_recipe_meal_has_leftovers(meal: MakeMeal, home: Household) -> None:
    meal(home)

    [error] = save(home, LeftoverTarget(LUNCH)).errors

    assert error.messages == ["Only a recipe meal can have leftovers"]


def test_an_empty_or_another_households_slot_is_not_found(
    source: PlannedMeal, other: Household
) -> None:
    [error] = save(other, LeftoverTarget(LUNCH)).errors

    assert isinstance(error, NotFoundError)


def test_needs_a_household() -> None:
    [error] = save(None).errors

    assert isinstance(error, ForbiddenError)
