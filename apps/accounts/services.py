from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.password_validation import validate_password
from django.core.validators import validate_email
from django.db import IntegrityError, transaction
from django.http import HttpRequest

from apps.accounts.models import Household, Membership, User


class EmailTaken(Exception):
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
    return user


def log_out(request: HttpRequest) -> None:
    logout(request)
