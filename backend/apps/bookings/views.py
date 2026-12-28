from rest_framework import permissions, serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import User

from .models import Booking
from .serializers import BookingCreateSerializer, BookingSerializer


class BookingView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        if user.role == User.Role.BUSINESS_OWNER:
            bookings = Booking.objects.filter(branch__business__owner=user)
        elif user.role == User.Role.STAFF:
            bookings = Booking.objects.filter(staff__user=user)
        else:
            bookings = Booking.objects.filter(customer=user)
        return Response(BookingSerializer(bookings, many=True).data)

    def post(self, request):
        if request.user.role != User.Role.CUSTOMER:
            return Response(
                {"detail": "Only customers can create bookings."},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = BookingCreateSerializer(
            data=request.data,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        booking = serializer.save()
        return Response(
            BookingSerializer(booking).data,
            status=status.HTTP_201_CREATED,
        )


class BookingDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, request, booking_id):
        booking = Booking.objects.filter(id=booking_id).first()
        if not booking:
            raise serializers.ValidationError({"detail": "Booking not found."})
        if request.user.role == User.Role.PLATFORM_ADMIN or request.user.is_superuser:
            return booking
        if booking.customer_id == request.user.id:
            return booking
        if (
            request.user.role == User.Role.BUSINESS_OWNER
            and booking.branch.business.owner_id == request.user.id
        ):
            return booking
        if request.user.role == User.Role.STAFF and hasattr(request.user, "staff_profile"):
            if booking.staff_id == request.user.staff_profile.id:
                return booking
        return None

    def get(self, request, booking_id):
        booking = self.get_object(request, booking_id)
        if not booking:
            return Response(
                {"detail": "You do not have access to this booking."},
                status=status.HTTP_403_FORBIDDEN,
            )
        return Response(BookingSerializer(booking).data)

    def post(self, request, booking_id):
        booking = self.get_object(request, booking_id)
        if not booking:
            return Response(
                {"detail": "You do not have access to this booking."},
                status=status.HTTP_403_FORBIDDEN,
            )
        action = request.data.get("action")
        if action == "cancel":
            if booking.status in {Booking.Status.COMPLETED, Booking.Status.CANCELLED}:
                return Response(
                    {"detail": "This booking cannot be cancelled."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            booking.status = Booking.Status.CANCELLED
            booking.save(update_fields=["status", "updated_at"])
            if hasattr(booking, "queue_entry"):
                booking.queue_entry.status = "cancelled"
                booking.queue_entry.save(update_fields=["status", "updated_at"])
            return Response(BookingSerializer(booking).data)
        return Response(
            {"detail": "Unsupported booking action."},
            status=status.HTTP_400_BAD_REQUEST,
        )
