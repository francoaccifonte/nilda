import secrets
from typing import Any, ClassVar

from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.db import models

from apps.accounts.domain.time_zones import DEFAULT_TIME_ZONE
from apps.accounts.public.tenancy import HouseholdQuerySet


class UserManager(BaseUserManager["User"]):
    def get_by_natural_key(self, email: str | None) -> User:
        return self.get(email=(email or "").lower())

    def create_user(
        self, email: str, password: str | None = None, **extra: Any
    ) -> User:
        user = self.model(email=email.lower(), **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user


class User(AbstractBaseUser):
    class Language(models.TextChoices):
        ENGLISH = "en"
        SPANISH = "es-AR"

    email = models.EmailField(unique=True)
    is_active = models.BooleanField(default=True)
    language = models.CharField(
        max_length=5, choices=Language, default=Language.ENGLISH
    )

    USERNAME_FIELD = "email"
    objects: ClassVar[UserManager] = UserManager()

    def __str__(self) -> str:
        return self.email


class Household(models.Model):
    name = models.CharField(max_length=100)
    time_zone = models.CharField(max_length=64, default=DEFAULT_TIME_ZONE)

    def __str__(self) -> str:
        return self.name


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


class PlanDefaults(models.Model):
    """No row means the domain defaults."""

    household = models.OneToOneField(Household, on_delete=models.CASCADE)
    start_weekday = models.PositiveSmallIntegerField()
    length_days = models.PositiveSmallIntegerField()
    meal_types = models.JSONField()

    objects = HouseholdQuerySet.as_manager()

    def __str__(self) -> str:
        return f"plan defaults of {self.household}"
