from django.contrib.auth import authenticate, login
from django.http import HttpRequest

from apps.accounts.models import User
from apps.accounts.public.households import memberships_of
from apps.accounts.services import SESSION_HOUSEHOLD
from shared.use_case import UseCase


class LogIn(UseCase[User]):
    def __init__(self, request: HttpRequest, email: str, password: str):
        super().__init__()
        self.request = request
        self.email = email
        self.password = password

    def validate(self) -> None:
        user = authenticate(self.request, email=self.email, password=self.password)
        if not isinstance(user, User):
            return self.add_unauthorized_error("Invalid email or password")
        self.user = user

    def _perform(self) -> None:
        user = self.user
        login(self.request, user)
        memberships = memberships_of(user.id)
        if len(memberships) == 1:
            self.request.session[SESSION_HOUSEHOLD] = memberships[0].household.id
        self.result = user
