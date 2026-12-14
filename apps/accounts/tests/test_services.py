from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from unittest import mock

import pytest
from django.contrib.sessions.backends.db import SessionStore
from django.core.exceptions import ValidationError
from django.db import IntegrityError, connection
from django.test import RequestFactory
from django.utils import timezone

from apps.accounts import services
from apps.accounts.models import Household, Invite, Membership, User
from apps.accounts.public.dtos import HouseholdDTO
from apps.accounts.public.households import memberships_of

pytestmark = pytest.mark.django_db

PASSWORD = "correct-horse-battery"


def test_sign_up_creates_a_household_owned_by_the_user() -> None:
    user = services.sign_up("Ana@example.com", PASSWORD, "Home")

    membership = Membership.objects.get()
    assert (membership.user, membership.role) == (user, "owner")
    assert membership.household.name == "Home"
    assert user.check_password(PASSWORD)


@pytest.mark.parametrize(
    ("email", "password"), [("ana@example.com", "123"), ("not-an-email", PASSWORD)]
)
def test_sign_up_rejects_invalid_input(email: str, password: str) -> None:
    with pytest.raises(ValidationError):
        services.sign_up(email, password, "Home")

    assert not User.objects.exists()


def test_sign_up_rejects_a_taken_email_and_leaves_no_household() -> None:
    services.sign_up("ana@example.com", PASSWORD, "Home")

    with pytest.raises(services.EmailTaken):
        services.sign_up("ANA@example.com", PASSWORD, "Second")

    assert Household.objects.count() == 1


def test_sign_up_reraises_other_integrity_errors() -> None:
    with mock.patch.object(Household.objects, "create", side_effect=IntegrityError):
        with pytest.raises(IntegrityError):
            services.sign_up("ana@example.com", PASSWORD, "Home")


def test_sign_up_stores_the_language() -> None:
    services.sign_up("ana@example.com", PASSWORD, "Home", "es-AR")

    assert User.objects.get().language == "es-AR"


def test_set_language_persists() -> None:
    user = services.sign_up("ana@example.com", PASSWORD, "Home")

    services.set_language(user, "es-AR")

    assert User.objects.get().language == "es-AR"


def owner(email: str = "ana@example.com", name: str = "Home") -> tuple[User, Invite]:
    user = services.sign_up(email, PASSWORD, name)
    [membership] = memberships_of(user.id)
    return user, services.create_invite(user.id, membership.household)


def test_an_invite_lasts_seven_days() -> None:
    _, invite = owner()

    lifetime = invite.expires_at - invite.created_at
    assert abs(lifetime - timedelta(days=7)) < timedelta(seconds=5)


def test_only_the_owner_creates_invites() -> None:
    _, invite = owner()
    household = HouseholdDTO(invite.household_id, "Home")
    bob = services.sign_up_with_invite("bob@example.com", PASSWORD, invite.token)
    eve = User.objects.create_user("eve@example.com")

    for user in (bob, eve):
        with pytest.raises(services.NotOwner):
            services.create_invite(user.id, household)


def test_accepting_an_invite_adds_a_member_and_uses_it_up() -> None:
    _, invite = owner()
    bob = services.sign_up("bob@example.com", PASSWORD, "Cabin")

    assert services.accept_invite(bob, invite.token) == invite.household_id

    assert [(m.household.name, m.role) for m in memberships_of(bob.id)] == [
        ("Cabin", "owner"),
        ("Home", "member"),
    ]
    invite.refresh_from_db()
    assert invite.used_by == bob
    with pytest.raises(services.InviteInvalid):
        services.invite_for(invite.token)


def test_a_member_cannot_accept_and_the_invite_stays_usable() -> None:
    ana, invite = owner()

    with pytest.raises(services.AlreadyMember):
        services.accept_invite(ana, invite.token)

    assert services.invite_for(invite.token) == invite


@pytest.mark.parametrize("token", ["unknown", "a\x00b"])
def test_an_unknown_token_is_invalid(token: str) -> None:
    with pytest.raises(services.InviteInvalid):
        services.invite_for(token)


def test_an_expired_invite_is_invalid() -> None:
    _, invite = owner()
    Invite.objects.update(expires_at=timezone.now())

    with pytest.raises(services.InviteInvalid):
        services.invite_for(invite.token)


def test_signing_up_with_an_invite_creates_no_household() -> None:
    _, invite = owner()

    bob = services.sign_up_with_invite("Bob@example.com", PASSWORD, invite.token)

    assert Household.objects.count() == 1
    assert [m.role for m in memberships_of(bob.id)] == ["member"]


def test_signing_up_with_a_bad_invite_leaves_no_user() -> None:
    with pytest.raises(services.InviteInvalid):
        services.sign_up_with_invite("bob@example.com", PASSWORD, "unknown")

    assert not User.objects.exists()


def test_signing_up_with_a_taken_email_keeps_the_invite() -> None:
    _, invite = owner()

    with pytest.raises(services.EmailTaken):
        services.sign_up_with_invite("ana@example.com", PASSWORD, invite.token)

    assert services.invite_for(invite.token) == invite


def test_signing_up_with_an_invite_validates_the_password() -> None:
    _, invite = owner()

    with pytest.raises(ValidationError):
        services.sign_up_with_invite("bob@example.com", "123", invite.token)


def test_signing_up_with_an_invite_reraises_other_integrity_errors() -> None:
    with mock.patch.object(User.objects, "create_user", side_effect=IntegrityError):
        with pytest.raises(IntegrityError):
            services.sign_up_with_invite("bob@example.com", PASSWORD, "unknown")


@pytest.mark.django_db(transaction=True)
def test_an_invite_used_concurrently_admits_one_user() -> None:
    _, invite = owner()
    users = [User.objects.create_user(f"{n}@example.com") for n in ("bob", "eve")]

    def accept(user: User) -> bool:
        try:
            services.accept_invite(user, invite.token)
            return True
        except services.InviteInvalid:
            return False
        finally:
            connection.close()

    with ThreadPoolExecutor(2) as pool:
        assert sorted(pool.map(accept, users)) == [False, True]


def test_selecting_a_household_stores_it_in_the_session() -> None:
    ana, invite = owner()
    request = RequestFactory().post("/")
    request.user = ana
    request.session = SessionStore()

    services.select_household(request, invite.household_id)

    assert request.session["household_id"] == invite.household_id


def test_selecting_another_household_is_refused() -> None:
    ana, _ = owner()
    request = RequestFactory().post("/")
    request.user = ana
    request.session = SessionStore()

    with pytest.raises(services.NotAMember):
        services.select_household(request, Household.objects.create(name="X").id)

    assert "household_id" not in request.session
