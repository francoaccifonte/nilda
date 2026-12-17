import pytest
from django.core.exceptions import ValidationError
from django.db import DataError

from apps.accounts.domain.time_zones import DEFAULT_TIME_ZONE
from apps.accounts.models import Household

pytestmark = pytest.mark.django_db


def test_time_zone_has_a_default() -> None:
    assert Household.objects.create(name="Home").time_zone == DEFAULT_TIME_ZONE


def test_is_shown_by_name() -> None:
    assert str(Household(name="Home")) == "Home"


def test_a_name_is_required() -> None:
    with pytest.raises(ValidationError, match="name"):
        Household().full_clean()


def test_an_over_long_name_is_not_stored() -> None:
    with pytest.raises(DataError):
        Household.objects.create(name="a" * 101)
