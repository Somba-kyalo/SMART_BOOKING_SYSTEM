from apps.businesses.models import Business
from apps.core.models import TimeStampedModel
from django.db import models


class BusinessBranch(TimeStampedModel):
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="branches")
    name = models.CharField(max_length=255)
    address = models.TextField()
    phone_number = models.CharField(max_length=32, blank=True)
    timezone = models.CharField(max_length=64, default="Africa/Nairobi")
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["business", "name"],
                name="unique_branch_name_per_business",
            )
        ]

    def __str__(self):
        return f"{self.business.name} - {self.name}"
