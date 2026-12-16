from django.contrib.auth.password_validation import validate_password
from django.core.validators import validate_email
from django.db import transaction

from apps.accounts.models import User
from apps.accounts.views.use_cases.accept_invite import AcceptInvite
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
        except Exception as e:
            self.add_error(e)

    def _perform(self) -> None:
        try:
            with transaction.atomic():
                user = User.objects.create_user(
                    self.email, self.password, language=self.language
                )
                AcceptInvite.perform_or_raise(user=user, token=self.token)
            self.result = user
        except Exception as error:
            if User.objects.filter(email=self.email).exists():
                self.add_conflict_error("Email already registered")
            else:
                self.add_error(error)
