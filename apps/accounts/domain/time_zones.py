from zoneinfo import available_timezones

DEFAULT_TIME_ZONE = "America/Argentina/Buenos_Aires"

# Files in the system's tz database that aren't zones a household can be in.
_NOT_ZONES = {"Factory", "localtime"}


def accepted_time_zones() -> list[str]:
    return sorted(available_timezones() - _NOT_ZONES)
