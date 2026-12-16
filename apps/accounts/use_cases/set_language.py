from apps.accounts.models import User
from shared.use_case import UseCase


class SetLanguage(UseCase[None]):
    def __init__(self, *, user: User, language: str):
        super().__init__()
        self.user = user
        self.language = language

    def _perform(self) -> None:
        self.user.language = self.language
        self.user.save(update_fields=["language"])
