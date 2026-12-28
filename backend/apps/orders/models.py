from django.conf import settings
from django.db import models

from apps.branches.models import BusinessBranch
from apps.core.models import TimeStampedModel
from apps.shop.models import Product


class Order(TimeStampedModel):
    class Status(models.TextChoices):
        RECEIVED = "received", "Received"
        ACCEPTED = "accepted", "Accepted"
        PREPARING = "preparing", "Preparing"
        READY = "ready", "Ready"
        DELIVERED = "delivered", "Delivered"
        CANCELLED = "cancelled", "Cancelled"

    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="orders")
    branch = models.ForeignKey(BusinessBranch, on_delete=models.PROTECT, related_name="orders")
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.RECEIVED)
    delivery_method = models.CharField(
        max_length=16,
        choices=[("collection", "Collection"), ("seat_delivery", "Seat delivery")],
        default="collection",
    )
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)


class OrderItem(TimeStampedModel):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
