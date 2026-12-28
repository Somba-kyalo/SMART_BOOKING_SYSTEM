from django.core.validators import MinValueValidator
from django.db import models

from apps.branches.models import BusinessBranch
from apps.businesses.models import Business
from apps.core.models import TimeStampedModel


class ServiceCategory(TimeStampedModel):
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="service_categories")
    name = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["business", "name"],
                name="unique_service_category_per_business",
            )
        ]

    def __str__(self):
        return self.name


class Service(TimeStampedModel):
    branch = models.ForeignKey(BusinessBranch, on_delete=models.CASCADE, related_name="services")
    category = models.ForeignKey(
        ServiceCategory,
        on_delete=models.PROTECT,
        related_name="services",
    )
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    duration_minutes = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    image = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["branch", "name"],
                name="unique_service_name_per_branch",
            )
        ]

    def __str__(self):
        return self.name


class StaffService(TimeStampedModel):
    staff = models.ForeignKey("staff.StaffProfile", on_delete=models.CASCADE, related_name="services")
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name="qualified_staff")

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["staff", "service"],
                name="unique_staff_service",
            )
        ]
