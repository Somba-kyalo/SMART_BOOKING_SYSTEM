from django.db import transaction
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import User
from apps.bookings.models import Booking

from .models import QueueEntry, QueueEvent


class QueueEntryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, entry_id):
        entry = QueueEntry.objects.select_related(
            "booking",
            "booking__branch",
            "booking__staff",
            "session",
        ).filter(id=entry_id).first()
        if not entry:
            return Response({"detail": "Queue entry not found."}, status=status.HTTP_404_NOT_FOUND)
        user = request.user
        allowed = (
            entry.booking.customer_id == user.id
            or (user.role == User.Role.BUSINESS_OWNER and entry.booking.branch.business.owner_id == user.id)
            or (user.role == User.Role.STAFF and entry.booking.staff.user_id == user.id)
            or user.is_superuser
        )
        if not allowed:
            return Response({"detail": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        ahead = QueueEntry.objects.filter(
            session=entry.session,
            queue_number__lt=entry.queue_number,
            status__in=[
                QueueEntry.Status.BOOKED,
                QueueEntry.Status.CHECKED_IN,
                QueueEntry.Status.WAITING,
                QueueEntry.Status.ALMOST_YOUR_TURN,
                QueueEntry.Status.READY_FOR_SERVICE,
            ],
        ).count()
        return Response({
            "id": entry.id,
            "queue_number": entry.queue_number,
            "status": entry.status,
            "ahead": ahead,
            "estimated_wait_minutes": entry.estimated_wait_minutes,
            "booking_reference": entry.booking.reference,
        })


class QueueTransitionView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @transaction.atomic
    def post(self, request, entry_id):
        user = request.user
        if user.role not in {User.Role.STAFF, User.Role.BUSINESS_OWNER, User.Role.PLATFORM_ADMIN} and not user.is_superuser:
            return Response({"detail": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        entry = QueueEntry.objects.select_for_update().select_related(
            "booking",
            "booking__branch",
            "booking__staff",
        ).filter(id=entry_id).first()
        if not entry:
            return Response({"detail": "Queue entry not found."}, status=status.HTTP_404_NOT_FOUND)
        if user.role == User.Role.STAFF and entry.booking.staff.user_id != user.id:
            return Response({"detail": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        if user.role == User.Role.BUSINESS_OWNER and entry.booking.branch.business.owner_id != user.id:
            return Response({"detail": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)

        new_status = request.data.get("status")
        valid_statuses = {choice for choice, _label in QueueEntry.Status.choices}
        if new_status not in valid_statuses:
            return Response({"detail": "Invalid queue status."}, status=status.HTTP_400_BAD_REQUEST)

        previous_status = entry.status
        entry.status = new_status
        entry.save(update_fields=["status", "updated_at"])
        QueueEvent.objects.create(
            entry=entry,
            event_type="status_transition",
            previous_status=previous_status,
            new_status=new_status,
            actor_id=user.id,
        )
        if new_status == QueueEntry.Status.IN_SERVICE:
            entry.booking.status = Booking.Status.IN_SERVICE
            entry.booking.save(update_fields=["status", "updated_at"])
        if new_status == QueueEntry.Status.COMPLETED:
            entry.booking.status = Booking.Status.COMPLETED
            entry.booking.save(update_fields=["status", "updated_at"])
        if new_status in {QueueEntry.Status.CANCELLED, QueueEntry.Status.NO_SHOW}:
            entry.booking.status = (
                Booking.Status.CANCELLED
                if new_status == QueueEntry.Status.CANCELLED
                else Booking.Status.NO_SHOW
            )
            entry.booking.save(update_fields=["status", "updated_at"])
        return Response({
            "id": entry.id,
            "previous_status": previous_status,
            "status": entry.status,
        })
