from django.db import models

from apps.accounts.domain.time_zones import DEFAULT_TIME_ZONE


class Household(models.Model):
    name = models.CharField(max_length=100)
    time_zone = models.CharField(max_length=64, default=DEFAULT_TIME_ZONE)

    def __str__(self) -> str:
        return self.name
