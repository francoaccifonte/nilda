from unittest import mock

from apps.accounts.domain.time_zones import DEFAULT_TIME_ZONE, accepted_time_zones


def test_the_default_is_accepted() -> None:
    assert DEFAULT_TIME_ZONE in accepted_time_zones()


def test_names_are_sorted_and_only_real_zones() -> None:
    names = {"localtime", "UTC", "Factory", "Europe/Madrid"}
    with mock.patch(
        "apps.accounts.domain.time_zones.available_timezones", return_value=names
    ):
        assert accepted_time_zones() == ["Europe/Madrid", "UTC"]
