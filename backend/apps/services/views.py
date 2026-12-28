from rest_framework import permissions, viewsets

from apps.accounts.models import User

from .models import Service, ServiceCategory
from .serializers import ServiceCategorySerializer, ServiceSerializer


class ServiceViewSet(viewsets.ModelViewSet):
    serializer_class = ServiceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == User.Role.PLATFORM_ADMIN or user.is_superuser:
            return Service.objects.all()
        if user.role == User.Role.BUSINESS_OWNER:
            return Service.objects.filter(branch__business__owner=user)
        return Service.objects.filter(
            branch__staff__user=user,
            is_active=True,
        ).distinct()


class ServiceCategoryViewSet(viewsets.ModelViewSet):
    serializer_class = ServiceCategorySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == User.Role.PLATFORM_ADMIN or user.is_superuser:
            return ServiceCategory.objects.all()
        if user.role == User.Role.BUSINESS_OWNER:
            return ServiceCategory.objects.filter(business__owner=user)
        return ServiceCategory.objects.filter(is_active=True)
