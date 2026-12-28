from django.db import transaction
from django.utils import timezone
from rest_framework import permissions, serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import User
from apps.analytics.models import DailyMetric
from apps.ai_assistant.models import AssistantConversation, AssistantMessage
from apps.audit.models import AuditLog
from apps.loyalty.models import LoyaltyAccount, LoyaltyTransaction
from apps.messaging.models import Conversation, Message
from apps.notifications.models import Notification
from apps.orders.models import Order, OrderItem
from apps.parking.models import ParkingReservation, ParkingSpace
from apps.payments.models import Payment, Refund
from apps.reviews.models import Review
from apps.shop.models import Product, ProductCategory
from apps.subscriptions.models import Subscription, SubscriptionPlan
from apps.vehicles.models import Vehicle


class TenantOwnedViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if user.is_superuser or user.role == User.Role.PLATFORM_ADMIN:
            return queryset
        if hasattr(queryset.model, "customer"):
            queryset = queryset.filter(customer=user)
        elif hasattr(queryset.model, "owner"):
            queryset = queryset.filter(owner=user)
        elif hasattr(queryset.model, "recipient"):
            queryset = queryset.filter(recipient=user)
        elif hasattr(queryset.model, "business"):
            queryset = queryset.filter(business__owner=user)
        elif hasattr(queryset.model, "branch"):
            queryset = queryset.filter(branch__business__owner=user)
        return queryset


class VehicleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehicle
        fields = "__all__"


class VehicleViewSet(TenantOwnedViewSet):
    queryset = Vehicle.objects.all()
    serializer_class = VehicleSerializer


class ParkingSpaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ParkingSpace
        fields = "__all__"


class ParkingSpaceViewSet(TenantOwnedViewSet):
    queryset = ParkingSpace.objects.all()
    serializer_class = ParkingSpaceSerializer


class ParkingReservationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ParkingReservation
        fields = "__all__"
        read_only_fields = ["customer"]

    def validate(self, attrs):
        if attrs["ends_at"] <= attrs["starts_at"]:
            raise serializers.ValidationError("End time must be after start time.")
        overlap = ParkingReservation.objects.filter(
            space=attrs["space"],
            starts_at__lt=attrs["ends_at"],
            ends_at__gt=attrs["starts_at"],
        ).exclude(status__in=[
            ParkingReservation.Status.CANCELLED,
            ParkingReservation.Status.COMPLETED,
        ])
        if overlap.exists():
            raise serializers.ValidationError("This parking space is already reserved.")
        return attrs


class ParkingReservationViewSet(TenantOwnedViewSet):
    queryset = ParkingReservation.objects.select_related("space", "vehicle").all()
    serializer_class = ParkingReservationSerializer

    def perform_create(self, serializer):
        serializer.save(customer=self.request.user)


class ProductCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductCategory
        fields = "__all__"


class ProductCategoryViewSet(TenantOwnedViewSet):
    queryset = ProductCategory.objects.all()
    serializer_class = ProductCategorySerializer


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = "__all__"


class ProductViewSet(TenantOwnedViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = "__all__"


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = "__all__"
        read_only_fields = ["customer", "total"]


class OrderViewSet(TenantOwnedViewSet):
    queryset = Order.objects.prefetch_related("items").all()
    serializer_class = OrderSerializer

    def perform_create(self, serializer):
        serializer.save(customer=self.request.user)

    @transaction.atomic
    @action(detail=True, methods=["post"])
    def update_status(self, request, pk=None):
        order = self.get_object()
        order.status = request.data.get("status", order.status)
        order.save(update_fields=["status", "updated_at"])
        return Response({"id": order.id, "status": order.status})


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = "__all__"
        read_only_fields = ["customer", "status", "provider_reference"]


class PaymentViewSet(TenantOwnedViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer

    def perform_create(self, serializer):
        serializer.save(customer=self.request.user)


class PaymentCallbackView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        payment_id = request.data.get("provider_reference")
        idempotency_key = request.data.get("idempotency_key")
        status_value = request.data.get("status")
        with transaction.atomic():
            payment = Payment.objects.select_for_update().filter(
                idempotency_key=idempotency_key
            ).first()
            if not payment:
                return Response({"detail": "Payment not found."}, status=status.HTTP_404_NOT_FOUND)
            if payment.status == Payment.Status.CONFIRMED:
                return Response({"status": payment.status, "duplicate": True})
            if status_value == "confirmed":
                payment.status = Payment.Status.CONFIRMED
            elif status_value == "failed":
                payment.status = Payment.Status.FAILED
            if payment_id:
                payment.provider_reference = str(payment_id)
            payment.save(update_fields=["status", "provider_reference", "updated_at"])
        return Response({"status": payment.status})


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = "__all__"
        read_only_fields = ["recipient", "delivered_at", "failure_reason"]


class NotificationViewSet(TenantOwnedViewSet):
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer

    @action(detail=True, methods=["post"])
    def mark_read(self, request, pk=None):
        notification = self.get_object()
        notification.is_read = True
        notification.save(update_fields=["is_read", "updated_at"])
        return Response({"id": notification.id, "is_read": True})


class ConversationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Conversation
        fields = "__all__"


class ConversationViewSet(TenantOwnedViewSet):
    queryset = Conversation.objects.prefetch_related("participants").all()
    serializer_class = ConversationSerializer


class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = "__all__"
        read_only_fields = ["sender", "read_at"]


class MessageViewSet(TenantOwnedViewSet):
    queryset = Message.objects.all()
    serializer_class = MessageSerializer

    def perform_create(self, serializer):
        serializer.save(sender=self.request.user)


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = "__all__"
        read_only_fields = ["customer", "business", "staff"]


class ReviewViewSet(TenantOwnedViewSet):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer


class LoyaltyAccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = LoyaltyAccount
        fields = "__all__"


class LoyaltyAccountViewSet(TenantOwnedViewSet):
    queryset = LoyaltyAccount.objects.all()
    serializer_class = LoyaltyAccountSerializer

    @transaction.atomic
    @action(detail=True, methods=["post"])
    def adjust_points(self, request, pk=None):
        account = self.get_object()
        try:
            points = int(request.data["points"])
        except (KeyError, TypeError, ValueError):
            return Response({"detail": "A numeric points value is required."}, status=status.HTTP_400_BAD_REQUEST)
        if account.points + points < 0:
            return Response({"detail": "Insufficient loyalty points."}, status=status.HTTP_400_BAD_REQUEST)
        account.points += points
        account.save(update_fields=["points", "updated_at"])
        LoyaltyTransaction.objects.create(
            account=account,
            points=points,
            reason=request.data.get("reason", "Manual adjustment"),
        )
        return Response({"id": account.id, "points": account.points})


class LoyaltyTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = LoyaltyTransaction
        fields = "__all__"


class LoyaltyTransactionViewSet(TenantOwnedViewSet):
    queryset = LoyaltyTransaction.objects.select_related("account").all()
    serializer_class = LoyaltyTransactionSerializer


class SubscriptionPlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubscriptionPlan
        fields = "__all__"


class SubscriptionPlanViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = SubscriptionPlan.objects.filter(is_active=True)
    serializer_class = SubscriptionPlanSerializer
    permission_classes = [permissions.AllowAny]


class SubscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subscription
        fields = "__all__"


class SubscriptionViewSet(TenantOwnedViewSet):
    queryset = Subscription.objects.select_related("business", "plan").all()
    serializer_class = SubscriptionSerializer


class DailyMetricSerializer(serializers.ModelSerializer):
    class Meta:
        model = DailyMetric
        fields = "__all__"


class DailyMetricViewSet(TenantOwnedViewSet):
    queryset = DailyMetric.objects.all()
    serializer_class = DailyMetricSerializer


class AuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = "__all__"
        read_only_fields = ["actor", "ip_address"]


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser or user.role == User.Role.PLATFORM_ADMIN:
            return self.queryset
        if user.role == User.Role.BUSINESS_OWNER:
            business_ids = user.owned_businesses.values_list("id", flat=True)
            return self.queryset.filter(business_id__in=business_ids)
        return self.queryset.none()


class AssistantConversationSerializer(serializers.ModelSerializer):
    class Meta:
        model = AssistantConversation
        fields = "__all__"
        read_only_fields = ["user"]


class AssistantConversationViewSet(TenantOwnedViewSet):
    queryset = AssistantConversation.objects.all()
    serializer_class = AssistantConversationSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class AssistantMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = AssistantMessage
        fields = "__all__"


class AssistantMessageViewSet(TenantOwnedViewSet):
    queryset = AssistantMessage.objects.all()
    serializer_class = AssistantMessageSerializer
