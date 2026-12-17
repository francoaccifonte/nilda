from typing import ClassVar

from django.db import models

from apps.accounts.models.household import Household
from apps.accounts.models.user import User
from apps.accounts.public.tenancy import HouseholdQuerySet


class Membership(models.Model):
    class Role(models.TextChoices):
        OWNER = "owner"
        MEMBER = "member"

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    household = models.ForeignKey(Household, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=Role)

    objects = HouseholdQuerySet.as_manager()

    class Meta:
        constraints: ClassVar = [
            models.UniqueConstraint(
                fields=["user", "household"], name="membership_user_household"
            )
        ]

    def __str__(self) -> str:
        return f"{self.user} ({self.role})"
