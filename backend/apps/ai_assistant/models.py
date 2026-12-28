from django.conf import settings
from django.db import models

from apps.businesses.models import Business
from apps.core.models import TimeStampedModel


class AssistantConversation(TimeStampedModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="assistant_conversations",
    )
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="assistant_conversations")


class AssistantMessage(TimeStampedModel):
    conversation = models.ForeignKey(
        AssistantConversation,
        on_delete=models.CASCADE,
        related_name="messages",
    )
    role = models.CharField(
        max_length=16,
        choices=[("user", "User"), ("assistant", "Assistant")],
    )
    content = models.TextField()
