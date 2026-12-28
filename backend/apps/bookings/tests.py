from datetime import timedelta

from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.branches.models import BusinessBranch
from apps.businesses.models import Business
from apps.services.models import Service, ServiceCategory, StaffService
from apps.staff.models import StaffProfile


class BookingApiTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            email="owner@example.com",
            password="StrongPass!123",
            full_name="Business Owner",
            role=User.Role.BUSINESS_OWNER,
        )
        self.customer = User.objects.create_user(
            email="customer@example.com",
            password="StrongPass!123",
            full_name="Test Customer",
            role=User.Role.CUSTOMER,
        )
        self.staff_user = User.objects.create_user(
            email="staff@example.com",
            password="StrongPass!123",
            full_name="Test Staff",
            role=User.Role.STAFF,
        )
        self.business = Business.objects.create(
            owner=self.owner,
            name="Premium Cuts",
            slug="premium-cuts",
            email="hello@premium-cuts.example",
            phone_number="+254700000001",
            status=Business.Status.ACTIVE,
        )
        self.branch = BusinessBranch.objects.create(
            business=self.business,
            name="Main Branch",
            address="Nairobi",
        )
        self.staff = StaffProfile.objects.create(
            user=self.staff_user,
            business=self.business,
            branch=self.branch,
            role="barber",
        )
        self.category = ServiceCategory.objects.create(
            business=self.business,
            name="Haircuts",
        )
        self.service = Service.objects.create(
            branch=self.branch,
            category=self.category,
            name="Full haircut",
            price="500.00",
            duration_minutes=30,
        )
        StaffService.objects.create(staff=self.staff, service=self.service)

    def test_customer_can_create_booking_and_receive_queue_number(self):
        self.client.force_authenticate(self.customer)
        starts_at = timezone.now() + timedelta(days=1)
        response = self.client.post(
            "/api/v1/bookings/",
            {
                "branch": str(self.branch.id),
                "staff": str(self.staff.id),
                "service_ids": [str(self.service.id)],
                "starts_at": starts_at.isoformat(),
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["queue_number"], 1)
        self.assertIsNotNone(response.data["reference"])

    def test_overlapping_booking_is_rejected(self):
        self.client.force_authenticate(self.customer)
        starts_at = timezone.now() + timedelta(days=1)
        payload = {
            "branch": str(self.branch.id),
            "staff": str(self.staff.id),
            "service_ids": [str(self.service.id)],
            "starts_at": starts_at.isoformat(),
        }

        first = self.client.post("/api/v1/bookings/", payload, format="json")
        second = self.client.post("/api/v1/bookings/", payload, format="json")

        self.assertEqual(first.status_code, status.HTTP_201_CREATED)
        self.assertEqual(second.status_code, status.HTTP_400_BAD_REQUEST)
