
from django.urls import path

from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    EmployeeCreateAPIView,
    EmployeeListAPIView,
    EmployeeStatusUpdateAPIView,
    EmployeeLoginAPIView,
    EmployeePasswordChangeAPIView,
    EmployeePasswordResetAPIView,
)

urlpatterns = [
    # Admin: Employee management
    path(
        "employees/",
        EmployeeListAPIView.as_view(),
        name="employee-list",
    ),

    path(
        "employees/create/",
        EmployeeCreateAPIView.as_view(),
        name="employee-create",
    ),

    path(
        "employees/<int:pk>/status/",
        EmployeeStatusUpdateAPIView.as_view(),
        name="employee-status-update",
    ),

    path(
        "employees/<int:pk>/reset-password/",
        EmployeePasswordResetAPIView.as_view(),
        name="employee-password-reset",
    ),

    # Employee authentication
    path(
        "login/",
        EmployeeLoginAPIView.as_view(),
        name="employee-login",
    ),

    path(
        "change-password/",
        EmployeePasswordChangeAPIView.as_view(),
        name="employee-change-password",
    ),

    path(
        "token/refresh/",
        TokenRefreshView.as_view(),
        name="token-refresh",
    ),
]
