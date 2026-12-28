from rest_framework import serializers

from .models import Business


class BusinessSerializer(serializers.ModelSerializer):
    class Meta:
        model = Business
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "email",
            "phone_number",
            "status",
            "created_at",
        ]
        read_only_fields = ["id", "slug", "status", "created_at"]
