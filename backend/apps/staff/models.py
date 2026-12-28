from django.conf import settings
from django.db import models

from apps.businesses.models import Business
from apps.branches.models import BusinessBranch
from apps.core.models import TimeStampedModel


class StaffRole(models.TextChoices):
    BARBER = "barber", "Barber"
    HAIR_STYLIST = "hair_stylist", "Hair stylist"
    NAIL_TECHNICIAN = "nail_technician", "Nail technician"
    MASSAGE_THERAPIST = "massage_therapist", "Massage therapist"
    BEAUTICIAN = "beautician", "Beautician"
    ATTENDANT = "attendant", "Attendant"
    RECEPTIONIST = "receptionist", "Receptionist"
    SHOP_ATTENDANT = "shop_attendant", "Shop attendant"
    BUSINESS_MANAGER = "business_manager", "Business manager"


class StaffProfile(TimeStampedModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="staff_profile",
    )
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="staff")
    branch = models.ForeignKey(BusinessBranch, on_delete=models.CASCADE, related_name="staff")
    role = models.CharField(max_length=32, choices=StaffRole.choices)
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["branch", "user"],
                name="unique_staff_member_per_branch",
            )
        ]

    def __str__(self):
        return f"{self.user.full_name} - {self.role}"


class Availability(TimeStampedModel):
    staff = models.ForeignKey(StaffProfile, on_delete=models.CASCADE, related_name="availability")
    weekday = models.PositiveSmallIntegerField(
        choices=[(index, name) for index, name in enumerate(
            ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
        )]
    )
    starts_at = models.TimeField()
    ends_at = models.TimeField()
    is_break = models.BooleanField(default=False)

    class Meta:
        ordering = ["weekday", "starts_at"]
