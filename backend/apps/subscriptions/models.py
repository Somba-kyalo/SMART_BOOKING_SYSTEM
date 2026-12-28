from django.db import models

from apps.businesses.models import Business
from apps.core.models import TimeStampedModel


class SubscriptionPlan(TimeStampedModel):
    name = models.CharField(max_length=64, unique=True)
    monthly_price = models.DecimalField(max_digits=12, decimal_places=2)
    staff_limit = models.PositiveIntegerField()
    branch_limit = models.PositiveIntegerField()
    has_payments = models.BooleanField(default=False)
    has_ai = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)


class Subscription(TimeStampedModel):
    class Status(models.TextChoices):
        TRIAL = "trial", "Trial"
        ACTIVE = "active", "Active"
        EXPIRED = "expired", "Expired"
        CANCELLED = "cancelled", "Cancelled"

    business = models.OneToOneField(Business, on_delete=models.CASCADE, related_name="subscription")
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.PROTECT)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.TRIAL)
    trial_ends_at = models.DateTimeField(null=True, blank=True)
    current_period_ends_at = models.DateTimeField()
