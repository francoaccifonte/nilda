from collections.abc import Callable

from django.http import HttpResponse

from apps.accounts.public.households import household_of
from apps.accounts.public.tenancy import HouseholdRequest


class HouseholdMiddleware:
    def __init__(
        self, get_response: Callable[[HouseholdRequest], HttpResponse]
    ) -> None:
        self.get_response = get_response

    def __call__(self, request: HouseholdRequest) -> HttpResponse:
        user = request.user
        request.household = household_of(user.id) if user.is_authenticated else None
        return self.get_response(request)
