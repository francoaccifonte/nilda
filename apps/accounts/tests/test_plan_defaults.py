import pytest

from apps.accounts.models import Household, PlanDefaults
from apps.accounts.public.dtos import HouseholdDTO, PlanDefaultsDTO
from apps.accounts.public.meal_types import MealType
from apps.accounts.public.plan_defaults import plan_defaults

pytestmark = pytest.mark.django_db


def household(name: str) -> HouseholdDTO:
    row = Household.objects.create(name=name)
    return HouseholdDTO(row.id, row.name, row.time_zone)


def save(owner: HouseholdDTO, meal_types: list[str]) -> None:
    PlanDefaults.objects.create(
        household_id=owner.id, start_weekday=0, length_days=3, meal_types=meal_types
    )


def test_a_household_without_saved_defaults_gets_the_standard_ones() -> None:
    assert plan_defaults(household("Home")) == PlanDefaultsDTO(
        6, 7, [MealType.LUNCH, MealType.DINNER]
    )


def test_reads_only_that_households_defaults() -> None:
    home, other = household("Home"), household("Other")
    save(other, ["snack"])

    assert plan_defaults(home).length_days == 7
    assert plan_defaults(other) == PlanDefaultsDTO(0, 3, [MealType.SNACK])


def test_a_corrupt_row_is_not_served() -> None:
    home = household("Home")
    save(home, ["brunch"])

    with pytest.raises(ValueError, match="brunch"):
        plan_defaults(home)
