from django.urls import path

from .views import QueueEntryView, QueueTransitionView

urlpatterns = [
    path("queue/entries/<uuid:entry_id>/", QueueEntryView.as_view(), name="queue-entry"),
    path("queue/entries/<uuid:entry_id>/transition/", QueueTransitionView.as_view(), name="queue-transition"),
]
