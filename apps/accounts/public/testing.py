from collections.abc import Callable

import pytest
from django.test import Client

from apps.accounts import services
from apps.accounts.public.dtos import HouseholdDTO
from apps.accounts.public.households import household_of

MemberClient = Callable[[str, str], tuple[Client, HouseholdDTO]]
AssertIsolated = Callable[[Client, str, int, int], None]


@pytest.fixture
def member_client(db: None) -> MemberClient:
    """A logged-in client for the owner of a new household."""

    def make(email: str, household_name: str) -> tuple[Client, HouseholdDTO]:
        user = services.sign_up(email, "correct-horse-battery", household_name)
        client = Client()
        client.force_login(user)
        household = household_of(user.id)
        assert household is not None
        return client, household

    return make


@pytest.fixture
def assert_isolated() -> AssertIsolated:
    """The client reads its own household's URL and gets 404 for another's."""

    def check(client: Client, path: str, own_id: int, other_id: int) -> None:
        assert client.get(path.format(id=own_id)).status_code == 200
        assert client.get(path.format(id=other_id)).status_code == 404

    return check
