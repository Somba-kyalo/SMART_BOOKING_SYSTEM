from rest_framework import serializers

from .models import BusinessBranch


class BranchSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessBranch
        fields = [
            "id",
            "business",
            "name",
            "address",
            "phone_number",
            "timezone",
            "is_active",
        ]
