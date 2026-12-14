from datetime import datetime, timedelta

INVITE_LIFETIME = timedelta(days=7)


def is_usable(expires_at: datetime, used_at: datetime | None, now: datetime) -> bool:
    return used_at is None and now < expires_at
