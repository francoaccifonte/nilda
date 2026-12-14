from collections.abc import Mapping
from typing import Any

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.password_validation import validate_password
from django.core.validators import validate_email
from django.db import IntegrityError, transaction
from django.http import HttpRequest
from django.utils import timezone

from apps.accounts.domain.invites import INVITE_LIFETIME, is_usable
from apps.accounts.models import Household, Invite, Membership, User
from apps.accounts.public.dtos import HouseholdDTO, MembershipDTO
from apps.accounts.public.households import membership_of, memberships_of

# Session key of the active household.
SESSION_HOUSEHOLD = "household_id"


class EmailTaken(Exception):
    pass


class NotAMember(Exception):
    pass


class NotOwner(Exception):
    pass


class AlreadyMember(Exception):
    pass


class InviteInvalid(Exception):
    pass


def sign_up(
    email: str, password: str, household_name: str, language: str = "en"
) -> User:
    email = email.lower()
    validate_email(email)
    validate_password(password, User(email=email))
    try:
        with transaction.atomic():
            user = User.objects.create_user(email, password, language=language)
            household = Household.objects.create(name=household_name)
            Membership.objects.create(
                user=user, household=household, role=Membership.Role.OWNER
            )
    except IntegrityError as error:
        if User.objects.filter(email=email).exists():
            raise EmailTaken from error
        raise
    return user


def set_language(user: User, language: str) -> None:
    user.language = language
    user.save(update_fields=["language"])


def log_in(request: HttpRequest, email: str, password: str) -> User | None:
    user = authenticate(request, email=email, password=password)
    if not isinstance(user, User):
        return None
    login(request, user)
    memberships = memberships_of(user.id)
    if len(memberships) == 1:
        request.session[SESSION_HOUSEHOLD] = memberships[0].household.id
    return user


def log_out(request: HttpRequest) -> None:
    logout(request)


def active_membership(user_id: int, session: Mapping[str, Any]) -> MembershipDTO | None:
    """The household picked in the session, else the user's only one."""
    memberships = memberships_of(user_id)
    selected = session.get(SESSION_HOUSEHOLD)
    for membership in memberships:
        if membership.household.id == selected:
            return membership
    return memberships[0] if len(memberships) == 1 else None


def select_household(request: HttpRequest, household_id: int) -> None:
    assert request.user.is_authenticated
    if membership_of(request.user.id, household_id) is None:
        raise NotAMember
    request.session[SESSION_HOUSEHOLD] = household_id


def create_invite(user_id: int, household: HouseholdDTO) -> Invite:
    membership = membership_of(user_id, household.id)
    if membership is None or membership.role != Membership.Role.OWNER:
        raise NotOwner
    return Invite.objects.create(
        household_id=household.id,
        created_by_id=user_id,
        expires_at=timezone.now() + INVITE_LIFETIME,
    )


def invite_for(token: str, *, lock: bool = False) -> Invite:
    """The usable invite with that token. `lock` requires a transaction."""
    invites = Invite.objects.select_for_update() if lock else Invite.objects.all()
    # Postgres text cannot hold NUL.
    invite = None if "\x00" in token else invites.filter(token=token).first()
    if invite is None or not is_usable(
        invite.expires_at, invite.used_at, timezone.now()
    ):
        raise InviteInvalid
    return invite


@transaction.atomic
def accept_invite(user: User, token: str) -> int:
    """Joins the invite's household and returns its id."""
    # The lock makes a second use wait, then find the invite used.
    invite = invite_for(token, lock=True)
    _, joined = Membership.objects.get_or_create(
        user=user,
        household_id=invite.household_id,
        defaults={"role": Membership.Role.MEMBER},
    )
    if not joined:
        raise AlreadyMember
    invite.used_by = user
    invite.used_at = timezone.now()
    invite.save(update_fields=["used_by", "used_at"])
    return invite.household_id


def sign_up_with_invite(
    email: str, password: str, token: str, language: str = "en"
) -> User:
    """Creates a user whose only household is the invite's."""
    email = email.lower()
    validate_email(email)
    validate_password(password, User(email=email))
    try:
        with transaction.atomic():
            user = User.objects.create_user(email, password, language=language)
            accept_invite(user, token)
    except IntegrityError as error:
        if User.objects.filter(email=email).exists():
            raise EmailTaken from error
        raise
    return user
