from rest_framework import permissions, viewsets

from apps.accounts.models import User

from .models import Business
from .serializers import BusinessSerializer


class BusinessViewSet(viewsets.ModelViewSet):
    serializer_class = BusinessSerializer

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return Business.objects.filter(status=Business.Status.ACTIVE)
        if user.role == User.Role.PLATFORM_ADMIN or user.is_superuser:
            return Business.objects.all()
        if user.role == User.Role.BUSINESS_OWNER:
            return Business.objects.filter(owner=user)
        return Business.objects.filter(status=Business.Status.ACTIVE)

    def get_permissions(self):
        if self.action in {"list", "retrieve"}:
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        if self.request.user.role not in {
            User.Role.BUSINESS_OWNER,
            User.Role.PLATFORM_ADMIN,
        } and not self.request.user.is_superuser:
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied("Only business owners can create businesses.")
        serializer.save(owner=self.request.user)
