from django.http import HttpRequest

from apps.accounts.public.households import membership_of
from apps.accounts.services import SESSION_HOUSEHOLD
from shared.use_case import UseCase


class SelectHousehold(UseCase[None]):
    def __init__(self, *, request: HttpRequest, household_id: int) -> None:
        super().__init__()
        self.request = request
        self.household_id = household_id

    def validate(self) -> None:
        assert self.request.user.is_authenticated
        if membership_of(self.request.user.id, self.household_id) is None:
            return self.add_not_found_error("Not Found")

    def _perform(self) -> None:
        self.request.session[SESSION_HOUSEHOLD] = self.household_id
