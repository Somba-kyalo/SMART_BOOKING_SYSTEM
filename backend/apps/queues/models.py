from django.db import models

from apps.bookings.models import Booking
from apps.branches.models import BusinessBranch
from apps.core.models import TimeStampedModel


class QueueSession(TimeStampedModel):
    class Status(models.TextChoices):
        OPEN = "open", "Open"
        PAUSED = "paused", "Paused"
        CLOSED = "closed", "Closed"

    branch = models.ForeignKey(BusinessBranch, on_delete=models.CASCADE, related_name="queue_sessions")
    date = models.DateField()
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.OPEN)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["branch", "date"],
                name="unique_queue_session_per_branch_day",
            )
        ]


class QueueEntry(TimeStampedModel):
    class Status(models.TextChoices):
        BOOKED = "booked", "Booked"
        CHECKED_IN = "checked_in", "Checked in"
        WAITING = "waiting", "Waiting"
        ALMOST_YOUR_TURN = "almost_your_turn", "Almost your turn"
        READY_FOR_SERVICE = "ready_for_service", "Ready for service"
        IN_SERVICE = "in_service", "In service"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"
        NO_SHOW = "no_show", "No-show"

    session = models.ForeignKey(QueueSession, on_delete=models.CASCADE, related_name="entries")
    booking = models.OneToOneField(Booking, on_delete=models.PROTECT, related_name="queue_entry")
    queue_number = models.PositiveIntegerField()
    status = models.CharField(max_length=32, choices=Status.choices, default=Status.BOOKED)
    estimated_wait_minutes = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["queue_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["session", "queue_number"],
                name="unique_queue_number_per_session",
            )
        ]


class QueueEvent(TimeStampedModel):
    entry = models.ForeignKey(QueueEntry, on_delete=models.CASCADE, related_name="history")
    event_type = models.CharField(max_length=64)
    previous_status = models.CharField(max_length=32, blank=True)
    new_status = models.CharField(max_length=32)
    details = models.JSONField(default=dict, blank=True)
    actor_id = models.UUIDField(null=True, blank=True)
