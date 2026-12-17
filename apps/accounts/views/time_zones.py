from django.http import HttpRequest
from ninja import Router
from ninja.security import django_auth

from apps.accounts.domain.time_zones import accepted_time_zones

router = Router(auth=django_auth)


@router.get("/time-zones", response=list[str])
def time_zones(request: HttpRequest) -> list[str]:
    return accepted_time_zones()
