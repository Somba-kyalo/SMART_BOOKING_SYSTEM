from django.conf import settings
from django.db import models

from apps.branches.models import BusinessBranch
from apps.core.models import TimeStampedModel
from apps.vehicles.models import Vehicle


class ParkingSpace(TimeStampedModel):
    branch = models.ForeignKey(BusinessBranch, on_delete=models.CASCADE, related_name="parking_spaces")
    label = models.CharField(max_length=32)
    hourly_fee = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["branch", "label"],
                name="unique_parking_space_per_branch",
            )
        ]


class ParkingReservation(TimeStampedModel):
    class Status(models.TextChoices):
        RESERVED = "reserved", "Reserved"
        OCCUPIED = "occupied", "Occupied"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="parking_reservations",
    )
    space = models.ForeignKey(ParkingSpace, on_delete=models.PROTECT, related_name="reservations")
    vehicle = models.ForeignKey(Vehicle, on_delete=models.PROTECT)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.RESERVED)

    class Meta:
        indexes = [models.Index(fields=["space", "starts_at", "ends_at"])]
