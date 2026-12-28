from django.db import models

from apps.branches.models import BusinessBranch
from apps.core.models import TimeStampedModel


class DailyMetric(TimeStampedModel):
    branch = models.ForeignKey(BusinessBranch, on_delete=models.CASCADE, related_name="daily_metrics")
    date = models.DateField()
    appointments = models.PositiveIntegerField(default=0)
    completed_appointments = models.PositiveIntegerField(default=0)
    cancellations = models.PositiveIntegerField(default=0)
    no_shows = models.PositiveIntegerField(default=0)
    revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    average_wait_minutes = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["branch", "date"],
                name="unique_daily_branch_metric",
            )
        ]
