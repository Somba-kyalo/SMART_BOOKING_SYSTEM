from rest_framework import status
from rest_framework.test import APITestCase

from .models import CustomerProfile, User


class AuthenticationTests(APITestCase):
    def test_customer_registration_creates_profile(self):
        response = self.client.post(
            "/api/v1/auth/register/",
            {
                "full_name": "Test Customer",
                "email": "customer@example.com",
                "phone_number": "+254700000000",
                "password": "StrongPass!123",
                "password_confirmation": "StrongPass!123",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(email="customer@example.com")
        self.assertEqual(user.role, User.Role.CUSTOMER)
        self.assertTrue(CustomerProfile.objects.filter(user=user).exists())

    def test_customer_cannot_register_with_mismatched_passwords(self):
        response = self.client.post(
            "/api/v1/auth/register/",
            {
                "full_name": "Test Customer",
                "email": "customer2@example.com",
                "password": "StrongPass!123",
                "password_confirmation": "DifferentPass!123",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
