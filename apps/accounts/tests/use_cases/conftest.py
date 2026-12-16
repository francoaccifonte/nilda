import pytest

from apps.accounts import services
from apps.accounts.models import Invite, User
from apps.accounts.public.households import memberships_of
from apps.accounts.tests.http_client import PASSWORD


@pytest.fixture
def owner_invite(db: None) -> tuple[User, Invite]:
    """Ana, owner of "Home", and an invite to it."""
    ana = services.sign_up("ana@example.com", PASSWORD, "Home")
    [membership] = memberships_of(ana.id)
    return ana, services.create_invite(ana.id, membership.household)
