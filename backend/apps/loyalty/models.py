from django.conf import settings
from django.db import models

from apps.businesses.models import Business
from apps.core.models import TimeStampedModel


class LoyaltyAccount(TimeStampedModel):
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="loyalty_accounts")
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="loyalty_accounts")
    points = models.PositiveIntegerField(default=0)
    level = models.CharField(max_length=32, default="Standard")

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["customer", "business"],
                name="unique_customer_loyalty_account",
            )
        ]


class LoyaltyTransaction(TimeStampedModel):
    account = models.ForeignKey(LoyaltyAccount, on_delete=models.CASCADE, related_name="transactions")
    points = models.IntegerField()
    reason = models.CharField(max_length=255)
