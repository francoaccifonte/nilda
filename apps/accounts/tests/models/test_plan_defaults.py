import pytest
from django.db import IntegrityError

from apps.accounts.models import Household, PlanDefaults
from apps.accounts.public.dtos import HouseholdDTO

pytestmark = pytest.mark.django_db


def save(household: Household, **fields: int) -> PlanDefaults:
    values = {"start_weekday": 0, "length_days": 3} | fields
    return PlanDefaults.objects.create(household=household, meal_types=[], **values)


def test_a_household_has_only_one_row() -> None:
    home = Household.objects.create(name="Home")
    save(home)

    with pytest.raises(IntegrityError):
        save(home)


@pytest.mark.parametrize("field", ["start_weekday", "length_days"])
def test_negative_numbers_are_not_stored(field: str) -> None:
    home = Household.objects.create(name="Home")

    with pytest.raises(IntegrityError):
        save(home, **{field: -1})


def test_for_household_excludes_other_households() -> None:
    home = Household.objects.create(name="Home")
    mine = save(home)
    save(Household.objects.create(name="Other"))

    rows = PlanDefaults.objects.for_household(
        HouseholdDTO(home.id, home.name, home.time_zone)
    )

    assert list(rows) == [mine]


def test_is_shown_by_household() -> None:
    home = Household.objects.create(name="Home")

    assert str(save(home)) == "plan defaults of Home"
