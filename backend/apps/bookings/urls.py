from django.urls import path

from .views import BookingView, BookingDetailView

urlpatterns = [
    path("bookings/", BookingView.as_view(), name="booking-list-create"),
    path("bookings/<uuid:booking_id>/", BookingDetailView.as_view(), name="booking-detail"),
]
