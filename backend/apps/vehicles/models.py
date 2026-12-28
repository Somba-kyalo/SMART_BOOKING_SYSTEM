from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class Vehicle(TimeStampedModel):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="vehicles",
    )
    registration_number = models.CharField(max_length=32)
    make = models.CharField(max_length=64)
    model = models.CharField(max_length=64)
    colour = models.CharField(max_length=32, blank=True)
    vehicle_type = models.CharField(max_length=32)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["owner", "registration_number"],
                name="unique_customer_vehicle",
            )
        ]
