
# Import Django URL routing
from django.urls import path

# Import employee API views
from .views import (
    EmployeeCreateAPIView,
    EmployeeLoginAPIView,
    EmployeePasswordChangeAPIView,
)

# Import JWT token refresh view
from rest_framework_simplejwt.views import TokenRefreshView


# Define Accounts application URL patterns
urlpatterns = [

    # System Admin creates employee accounts
    path(
        "employees/create/",
        EmployeeCreateAPIView.as_view(),
        name="employee-create"
    ),

    # Employee login and JWT token generation
    path(
        "login/",
        EmployeeLoginAPIView.as_view(),
        name="employee-login"
    ),

    # Employee changes temporary password
    path(
        "change-password/",
        EmployeePasswordChangeAPIView.as_view(),
        name="employee-change-password"
    ),

    # Refresh an existing JWT access token
    path(
        "token/refresh/",
        TokenRefreshView.as_view(),
        name="token-refresh"
    ),
]
