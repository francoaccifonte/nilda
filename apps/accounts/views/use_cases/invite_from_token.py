from django.utils import timezone

from apps.accounts.domain.invites import is_usable
from apps.accounts.models import Invite
from shared.use_case import UseCase

# def invite_for(token: str, *, lock: bool = False) -> Invite:
#     """The usable invite with that token. `lock` requires a transaction."""
#     invites = Invite.objects.select_for_update() if lock else Invite.objects.all()
#     # Postgres text cannot hold NUL.
#     invite = None if "\x00" in token else invites.filter(token=token).first()
#     if invite is None or not is_usable(
#         invite.expires_at, invite.used_at, timezone.now()
#     ):
#         raise Invite.InviteInvalid
#     return invite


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
            self.add_error("Invalid invite")
        if not is_usable(invite.expires_at, invite.used_at, timezone.now()):
            self.add_error("Invite expired")

        self.result = invite
