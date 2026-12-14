from datetime import UTC, datetime, timedelta

import pytest

from apps.accounts.domain.invites import is_usable

NOW = datetime(2026, 1, 1, tzinfo=UTC)
SOON = NOW + timedelta(seconds=1)


@pytest.mark.parametrize(
    ("expires_at", "used_at", "usable"),
    [(SOON, None, True), (NOW, None, False), (SOON, NOW, False)],
)
def test_an_invite_is_usable_once_until_it_expires(
    expires_at: datetime, used_at: datetime | None, usable: bool
) -> None:
    assert is_usable(expires_at, used_at, NOW) is usable
