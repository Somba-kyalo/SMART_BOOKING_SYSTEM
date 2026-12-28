from django.db import models

from apps.branches.models import BusinessBranch
from apps.core.models import TimeStampedModel


class ProductCategory(TimeStampedModel):
    branch = models.ForeignKey(BusinessBranch, on_delete=models.CASCADE, related_name="product_categories")
    name = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)


class Product(TimeStampedModel):
    branch = models.ForeignKey(BusinessBranch, on_delete=models.CASCADE, related_name="products")
    category = models.ForeignKey(ProductCategory, on_delete=models.PROTECT, related_name="products")
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    image = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
