from django.utils import timezone

from apps.accounts.domain.invites import INVITE_LIFETIME
from apps.accounts.models import Invite, Membership
from apps.accounts.public.households import membership_of
from apps.accounts.public.tenancy import HouseholdRequest
from shared.use_case import UseCase


class CreateInvite(UseCase[Invite]):
    def __init__(self, *, request: HouseholdRequest, household_id: int) -> None:
        super().__init__()
        self.request = request
        self.household_id = household_id

    def validate(self) -> None:
        household = self.request.household
        if household is None or household.id != self.household_id:
            return self.add_not_found_error("Not Found")

        assert self.request.user.is_authenticated
        membership = membership_of(self.request.user.id, household.id)
        if membership is None or membership.role != Membership.Role.OWNER:
            return self.add_forbidden_error("Only the owner can invite")

    def _perform(self) -> None:
        assert self.request.user.is_authenticated
        self.result = Invite.objects.create(
            household_id=self.household_id,
            created_by_id=self.request.user.id,
            expires_at=timezone.now() + INVITE_LIFETIME,
        )
