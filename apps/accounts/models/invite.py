import secrets

from django.db import models

from apps.accounts.models.household import Household
from apps.accounts.models.user import User
from apps.accounts.public.tenancy import HouseholdQuerySet


def invite_token() -> str:
    return secrets.token_urlsafe(32)


class Invite(models.Model):
    household = models.ForeignKey(Household, on_delete=models.CASCADE)
    token = models.CharField(max_length=43, unique=True, default=invite_token)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    used_by = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    used_at = models.DateTimeField(null=True, blank=True)

    objects = HouseholdQuerySet.as_manager()

    def __str__(self) -> str:
        return f"invite to {self.household}"
