
from django.urls import path

from .views import (
    CustomerListCreateAPIView,
    TicketListCreateAPIView,
    TicketDetailAPIView,
)

urlpatterns = [
    path(
        "customers/",
        CustomerListCreateAPIView.as_view(),
        name="customer-list-create",
    ),
    path(
        "",
        TicketListCreateAPIView.as_view(),
        name="ticket-list-create",
    ),
    path(
        "<int:pk>/",
        TicketDetailAPIView.as_view(),
        name="ticket-detail",
    ),
]
