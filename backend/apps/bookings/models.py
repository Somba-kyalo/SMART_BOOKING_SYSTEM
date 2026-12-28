from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from apps.branches.models import BusinessBranch
from apps.core.models import TimeStampedModel
from apps.services.models import Service
from apps.staff.models import StaffProfile


class Booking(TimeStampedModel):
    class Status(models.TextChoices):
        AWAITING_CONFIRMATION = "awaiting_confirmation", "Awaiting confirmation"
        BOOKED = "booked", "Booked"
        CHECKED_IN = "checked_in", "Checked in"
        WAITING = "waiting", "Waiting"
        IN_SERVICE = "in_service", "In service"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"
        NO_SHOW = "no_show", "No-show"

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="appointments",
    )
    branch = models.ForeignKey(BusinessBranch, on_delete=models.PROTECT, related_name="bookings")
    staff = models.ForeignKey(
        StaffProfile,
        on_delete=models.PROTECT,
        related_name="appointments",
    )
    status = models.CharField(
        max_length=32,
        choices=Status.choices,
        default=Status.AWAITING_CONFIRMATION,
    )
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    reference = models.CharField(max_length=32, unique=True)
    notes = models.TextField(blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["branch", "starts_at"]),
            models.Index(fields=["staff", "starts_at", "ends_at"]),
            models.Index(fields=["customer", "status"]),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(ends_at__gt=models.F("starts_at")),
                name="booking_end_after_start",
            ),
            models.UniqueConstraint(
                fields=["staff", "starts_at", "ends_at"],
                name="unique_exact_staff_booking",
            ),
        ]

    def clean(self):
        super().clean()
        if self.staff.branch_id != self.branch_id:
            raise ValidationError("The assigned staff member must belong to the booking branch.")
        if self.status not in {self.Status.CANCELLED, self.Status.COMPLETED}:
            overlapping = Booking.objects.filter(
                staff=self.staff,
                starts_at__lt=self.ends_at,
                ends_at__gt=self.starts_at,
            ).exclude(status__in=[self.Status.CANCELLED, self.Status.COMPLETED])
            if self.pk:
                overlapping = overlapping.exclude(pk=self.pk)
            if overlapping.exists():
                raise ValidationError("The staff member already has an overlapping appointment.")

    def __str__(self):
        return f"{self.reference} - {self.customer.email}"


class BookingService(TimeStampedModel):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="booking_services")
    service = models.ForeignKey(Service, on_delete=models.PROTECT)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["booking", "service"],
                name="unique_service_per_booking",
            )
        ]
