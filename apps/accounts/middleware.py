from collections.abc import Callable

from django.http import HttpResponse

from apps.accounts import services
from apps.accounts.public.tenancy import HouseholdRequest


class HouseholdMiddleware:
    def __init__(
        self, get_response: Callable[[HouseholdRequest], HttpResponse]
    ) -> None:
        self.get_response = get_response

    def __call__(self, request: HouseholdRequest) -> HttpResponse:
        user = request.user
        request.household = None
        if user.is_authenticated:
            active = services.active_membership(user.id, request.session)
            request.household = active.household if active else None
        return self.get_response(request)
