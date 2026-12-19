import pytest

from apps.accounts.public.testing import AssertIsolated, MemberClient

pytestmark = pytest.mark.django_db

PATH = "/api/v1/households/{id}"


def test_member_client_is_logged_in_as_the_owner_of_a_new_household(
    member_client: MemberClient,
) -> None:
    client, household = member_client("ana@example.com", "Home")

    response = client.get(PATH.format(id=household.id))

    assert household.name == "Home"
    assert response.json()["members"][0]["email"] == "ana@example.com"


def test_assert_isolated_passes_when_the_other_household_is_hidden(
    member_client: MemberClient, assert_isolated: AssertIsolated
) -> None:
    client, own = member_client("ana@example.com", "Home")
    _, other = member_client("bob@example.com", "Other")

    assert_isolated(client, PATH, own.id, other.id)


def test_assert_isolated_fails_when_the_other_household_is_readable(
    member_client: MemberClient, assert_isolated: AssertIsolated
) -> None:
    client, own = member_client("ana@example.com", "Home")

    with pytest.raises(AssertionError):
        assert_isolated(client, PATH, own.id, own.id)
