"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter

from config.api import (
    AssistantConversationViewSet,
    AuditLogViewSet,
    ConversationViewSet,
    DailyMetricViewSet,
    LoyaltyAccountViewSet,
    LoyaltyTransactionViewSet,
    MessageViewSet,
    NotificationViewSet,
    OrderViewSet,
    ParkingReservationViewSet,
    ParkingSpaceViewSet,
    PaymentCallbackView,
    PaymentViewSet,
    ProductCategoryViewSet,
    ProductViewSet,
    ReviewViewSet,
    SubscriptionPlanViewSet,
    SubscriptionViewSet,
    VehicleViewSet,
)


router = DefaultRouter()
router.register("vehicles", VehicleViewSet, basename="vehicle")
router.register("parking-spaces", ParkingSpaceViewSet, basename="parking-space")
router.register("parking-reservations", ParkingReservationViewSet, basename="parking-reservation")
router.register("product-categories", ProductCategoryViewSet, basename="product-category")
router.register("products", ProductViewSet, basename="product")
router.register("orders", OrderViewSet, basename="order")
router.register("payments", PaymentViewSet, basename="payment")
router.register("notifications", NotificationViewSet, basename="notification")
router.register("conversations", ConversationViewSet, basename="conversation")
router.register("messages", MessageViewSet, basename="message")
router.register("reviews", ReviewViewSet, basename="review")
router.register("loyalty-accounts", LoyaltyAccountViewSet, basename="loyalty-account")
router.register("loyalty-transactions", LoyaltyTransactionViewSet, basename="loyalty-transaction")
router.register("subscription-plans", SubscriptionPlanViewSet, basename="subscription-plan")
router.register("subscriptions", SubscriptionViewSet, basename="subscription")
router.register("metrics", DailyMetricViewSet, basename="daily-metric")
router.register("audit-logs", AuditLogViewSet, basename="audit-log")
router.register("assistant-conversations", AssistantConversationViewSet, basename="assistant-conversation")


def health(request):
    return JsonResponse({"status": "ok", "service": "smartbook-api"})

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/health/', health),
    path('api/v1/', include('apps.accounts.urls')),
    path('api/v1/', include('apps.businesses.urls')),
    path('api/v1/', include('apps.branches.urls')),
    path('api/v1/', include('apps.services.urls')),
    path('api/v1/', include('apps.bookings.urls')),
    path('api/v1/', include('apps.queues.urls')),
    path("api/v1/payments/callback/", PaymentCallbackView.as_view(), name="payment-callback"),
    path("api/v1/", include(router.urls)),
    path('api/v1/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema')),
]
