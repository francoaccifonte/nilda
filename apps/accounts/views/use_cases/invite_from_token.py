from django.utils import timezone

from apps.accounts.domain.invites import is_usable
from apps.accounts.models import Invite
from shared.use_case import UseCase


class InviteFromToken(UseCase[Invite]):
    def __init__(self, *, token: str, lock: bool = False):
        super().__init__()
        self.token = token
        self.lock = lock

    def validate(self) -> None:
        if "\x00" in self.token:
            return self.add_error("Invalid invite")

    def _perform(self) -> None:
        invites = (
            Invite.objects.select_for_update() if self.lock else Invite.objects.all()
        )
        invite = invites.filter(token=self.token).first()

        if invite is None:
            return self.add_not_found_error("Invalid invite")
        if not is_usable(invite.expires_at, invite.used_at, timezone.now()):
            return self.add_error("Invite expired")

        self.result = invite
