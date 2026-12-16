from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import IntegrityError, transaction

from apps.accounts.models import User
from apps.accounts.use_cases.accept_invite import AcceptInvite
from shared.use_case import UseCase


class SignUpWithInvite(UseCase[User]):
    def __init__(self, *, email: str, password: str, token: str, language: str = "en"):
        super().__init__()
        self.email = email.lower()
        self.password = password
        self.token = token
        self.language = language

    def validate(self) -> None:
        try:
            validate_email(self.email)
            validate_password(self.password, User(email=self.email))
        except ValidationError as e:
            self.add_error(e)

    def _perform(self) -> None:
        try:
            with transaction.atomic():
                user = User.objects.create_user(
                    self.email, self.password, language=self.language
                )
                accept_invite = AcceptInvite.perform(user=user, token=self.token)
                if not accept_invite.is_valid():
                    transaction.set_rollback(True)
                    return self.add_errors(accept_invite.errors)
        except IntegrityError:
            if User.objects.filter(email=self.email).exists():
                return self.add_conflict_error("Email already registered")
            raise
        self.result = user
