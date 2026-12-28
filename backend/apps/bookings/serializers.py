import uuid
from datetime import timedelta

from django.db import transaction
from django.db import models
from django.utils import timezone
from rest_framework import serializers

from apps.queues.models import QueueEntry, QueueSession
from apps.services.models import Service
from apps.staff.models import StaffProfile

from .models import Booking, BookingService


class BookingCreateSerializer(serializers.Serializer):
    branch = serializers.UUIDField()
    staff = serializers.UUIDField()
    service_ids = serializers.ListField(
        child=serializers.UUIDField(),
        allow_empty=False,
    )
    starts_at = serializers.DateTimeField()
    notes = serializers.CharField(required=False, allow_blank=True, default="")

    def validate_starts_at(self, value):
        if value <= timezone.now():
            raise serializers.ValidationError("Start time must be in the future.")
        return value

    def validate(self, attrs):
        staff = StaffProfile.objects.select_related("branch").filter(
            id=attrs["staff"],
            branch_id=attrs["branch"],
            is_active=True,
        ).first()
        if not staff:
            raise serializers.ValidationError(
                {"staff": "The selected staff member is unavailable for this branch."}
            )

        services = list(
            Service.objects.filter(
                id__in=attrs["service_ids"],
                branch_id=attrs["branch"],
                is_active=True,
            )
        )
        if len(services) != len(set(attrs["service_ids"])):
            raise serializers.ValidationError(
                {"service_ids": "One or more selected services are invalid."}
            )
        attrs["_staff"] = staff
        attrs["_services"] = services
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        staff = StaffProfile.objects.select_for_update().get(pk=validated_data["_staff"].pk)
        duration = sum(service.duration_minutes for service in validated_data["_services"])
        ends_at = validated_data["starts_at"] + timedelta(minutes=duration)

        overlap = Booking.objects.select_for_update().filter(
            staff=staff,
            starts_at__lt=ends_at,
            ends_at__gt=validated_data["starts_at"],
        ).exclude(status__in=[
            Booking.Status.CANCELLED,
            Booking.Status.COMPLETED,
        ])
        if overlap.exists():
            raise serializers.ValidationError(
                {"starts_at": "The staff member already has an overlapping appointment."}
            )

        booking = Booking.objects.create(
            customer=self.context["request"].user,
            branch=staff.branch,
            staff=staff,
            starts_at=validated_data["starts_at"],
            ends_at=ends_at,
            reference=f"SB-{uuid.uuid4().hex[:10].upper()}",
            notes=validated_data["notes"],
            status=Booking.Status.BOOKED,
        )
        BookingService.objects.bulk_create([
            BookingService(booking=booking, service=service)
            for service in validated_data["_services"]
        ])

        session_date = booking.starts_at.date()
        session, _ = QueueSession.objects.select_for_update().get_or_create(
            branch=booking.branch,
            date=session_date,
        )
        next_number = (
            QueueEntry.objects.filter(session=session).aggregate(
                last=models.Max("queue_number")
            )["last"]
            or 0
        ) + 1
        entry = QueueEntry.objects.create(
            session=session,
            booking=booking,
            queue_number=next_number,
            status=QueueEntry.Status.BOOKED,
            estimated_wait_minutes=duration,
        )
        return booking


class BookingSerializer(serializers.ModelSerializer):
    queue_number = serializers.SerializerMethodField()
    queue_status = serializers.SerializerMethodField()

    class Meta:
        model = Booking
        fields = [
            "id",
            "reference",
            "branch",
            "staff",
            "status",
            "starts_at",
            "ends_at",
            "notes",
            "queue_number",
            "queue_status",
            "created_at",
        ]

    def get_queue_number(self, obj):
        return getattr(obj.queue_entry, "queue_number", None)

    def get_queue_status(self, obj):
        return getattr(obj.queue_entry, "status", None)
