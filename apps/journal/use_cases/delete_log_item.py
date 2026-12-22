from apps.accounts.public.tenancy import HouseholdRequest
from apps.journal.domain.day import Day
from apps.journal.models import LogItem
from apps.journal.use_cases.day_log import DayLog
from shared.use_case import UseCase


class DeleteLogItem(UseCase[Day]):
    """Removes one of the user's lines; the result is the line's whole day."""

    def __init__(self, *, request: HouseholdRequest, item_id: int) -> None:
        super().__init__()
        self.request = request
        self.item_id = item_id

    def validate(self) -> None:
        household = self.request.household
        if household is None:
            return self.add_forbidden_error("Choose a household first")
        assert self.request.user.is_authenticated
        self.item = (
            LogItem.objects.owned_by(household, self.request.user.id)
            .filter(id=self.item_id)
            .first()
        )
        if self.item is None:
            self.add_not_found_error("Not Found")

    def _perform(self) -> None:
        assert self.item is not None
        self.item.delete()
        self.result = self.chain(
            DayLog, request=self.request, day=self.item.date
        ).result
