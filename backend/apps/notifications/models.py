from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class Notification(TimeStampedModel):
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    event_type = models.CharField(max_length=64)
    title = models.CharField(max_length=255)
    message = models.TextField()
    channel = models.CharField(
        max_length=16,
        choices=[("in_app", "In app"), ("sms", "SMS"), ("email", "Email"), ("whatsapp", "WhatsApp")],
    )
    is_read = models.BooleanField(default=False)
    delivered_at = models.DateTimeField(null=True, blank=True)
    failure_reason = models.TextField(blank=True)
