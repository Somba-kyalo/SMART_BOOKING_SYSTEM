from rest_framework import permissions, viewsets

from apps.accounts.models import User

from .models import BusinessBranch
from .serializers import BranchSerializer


class BranchViewSet(viewsets.ModelViewSet):
    serializer_class = BranchSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == User.Role.PLATFORM_ADMIN or user.is_superuser:
            return BusinessBranch.objects.all()
        if user.role == User.Role.BUSINESS_OWNER:
            return BusinessBranch.objects.filter(business__owner=user)
        return BusinessBranch.objects.filter(
            staff__user=user,
            is_active=True,
        ).distinct()
