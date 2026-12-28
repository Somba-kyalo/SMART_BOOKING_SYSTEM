from rest_framework import serializers

from .models import Service, ServiceCategory


class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = [
            "id",
            "branch",
            "category",
            "name",
            "description",
            "price",
            "duration_minutes",
            "image",
            "is_active",
        ]


class ServiceCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceCategory
        fields = ["id", "business", "name", "is_active"]
