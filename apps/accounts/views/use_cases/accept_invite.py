from django.db import transaction
from django.utils import timezone

from apps.accounts.models import Membership, User
from apps.accounts.views.use_cases.invite_from_token import InviteFromToken
from shared.use_case import UseCase


class AcceptInvite(UseCase[int]):
    def __init__(self, user: User, token: str) -> None:
        super().__init__()
        self.user = user
        self.token = token

    @transaction.atomic
    def _perform(self) -> None:
        invite_uc = InviteFromToken.perform(token=self.token, lock=True)

        if invite_uc.is_valid():
            assert invite_uc.result is not None
            self.invite = invite_uc.result
        else:
            transaction.set_rollback(True)
            return self.add_errors(invite_uc.errors)

        _, joined = Membership.objects.get_or_create(
            user=self.user,
            household_id=self.invite.household_id,
            defaults={"role": Membership.Role.MEMBER},
        )
        if not joined:
            self.add_conflict_error("You are already a member of this household")
            transaction.set_rollback(True)
            return

        self.invite.used_by = self.user
        self.invite.used_at = timezone.now()
        self.invite.save(update_fields=["used_by", "used_at"])
        self.result = self.invite.household_id
