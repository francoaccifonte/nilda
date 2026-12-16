from collections.abc import Callable

import pytest
from django.test import Client

from apps.accounts.public.dtos import HouseholdDTO
from apps.accounts.public.households import memberships_of
from apps.accounts.use_cases.sign_up import SignUp

MemberClient = Callable[[str, str], tuple[Client, HouseholdDTO]]
AssertIsolated = Callable[[Client, str, int, int], None]


@pytest.fixture
def member_client(db: None) -> MemberClient:
    """A logged-in client for the owner of a new household."""

    def make(email: str, household_name: str) -> tuple[Client, HouseholdDTO]:
        user = SignUp.perform_or_raise(
            email=email,
            password="correct-horse-battery",
            household_name=household_name,
        ).result
        assert user is not None
        client = Client()
        client.force_login(user)
        [membership] = memberships_of(user.id)
        return client, membership.household

    return make


@pytest.fixture
def assert_isolated() -> AssertIsolated:
    """The client reads its own household's URL and gets 404 for another's."""

    def check(client: Client, path: str, own_id: int, other_id: int) -> None:
        assert client.get(path.format(id=own_id)).status_code == 200
        assert client.get(path.format(id=other_id)).status_code == 404

    return check
