
# ============================================================
# IMPORTS
# ============================================================

# Get the configured Django User model.
from django.contrib.auth import get_user_model

# Database transaction support.
from django.db import transaction

# Django REST Framework imports.
from rest_framework import generics, permissions, status

# API response functionality.
from rest_framework.response import Response

# Permission exception.
from rest_framework.exceptions import PermissionDenied

# JWT login view.
from rest_framework_simplejwt.views import TokenObtainPairView

# Employee serializers and temporary password generator.
from .serializers import (
    EmployeeCreateSerializer,
    EmployeePasswordChangeSerializer,
    generate_temporary_password,
)

# Custom JWT serializer.
from .token_serializers import EmployeeTokenObtainPairSerializer


# Get the configured Django User model.
User = get_user_model()


# ============================================================
# 1. SYSTEM ADMIN PERMISSION
# ============================================================

class IsSystemAdmin(permissions.BasePermission):
    """
    Only authenticated Django superusers can access
    employee administration APIs.
    """

    def has_permission(self, request, view):

        return (
            request.user
            and request.user.is_authenticated
            and request.user.is_superuser
        )


# ============================================================
# 2. CREATE EMPLOYEE API
# ============================================================

class EmployeeCreateAPIView(generics.CreateAPIView):
    """
    Admin creates Support Agent and IT Team accounts.

    A secure temporary password is generated automatically.
    The employee must change it after first login.
    """

    serializer_class = EmployeeCreateSerializer
    permission_classes = [IsSystemAdmin]

    def create(self, request, *args, **kwargs):

        # Validate employee information.
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Create employee and associated profile.
        user = serializer.save()

        # Return employee information.
        return Response(
            {
                "message": "Employee account created successfully.",

                "employee": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "role": user.profile.role,
                    "department": user.profile.department,
                    "phone": user.profile.phone,
                    "is_active": user.is_active,
                },

                # Temporary password is returned only once.
                "temporary_password": user._temporary_password,

                "must_change_password": (
                    user.profile.must_change_password
                ),
            },
            status=status.HTTP_201_CREATED
        )


# ============================================================
# 3. EMPLOYEE LIST API
# ============================================================

class EmployeeListAPIView(generics.ListAPIView):
    """
    Admin can view all registered employees.

    Superuser accounts are excluded.
    """

    permission_classes = [IsSystemAdmin]

    def get_queryset(self):

        return User.objects.filter(
            is_superuser=False,
            profile__isnull=False,
        ).select_related(
            "profile"
        ).order_by("id")

    def list(self, request, *args, **kwargs):

        employees = self.get_queryset()

        # Prepare employee information for the API response.
        employee_data = [
            {
                "id": employee.id,
                "username": employee.username,
                "email": employee.email,
                "first_name": employee.first_name,
                "last_name": employee.last_name,
                "role": employee.profile.role,
                "department": employee.profile.department,
                "phone": employee.profile.phone,
                "is_active": employee.is_active,
                "must_change_password": (
                    employee.profile.must_change_password
                ),
                "date_joined": employee.date_joined,
            }
            for employee in employees
        ]

        return Response(
            {
                "count": len(employee_data),
                "employees": employee_data,
            },
            status=status.HTTP_200_OK
        )


# ============================================================
# 4. EMPLOYEE ACTIVATE / DEACTIVATE API
# ============================================================

class EmployeeStatusUpdateAPIView(generics.GenericAPIView):
    """
    Admin can activate or deactivate an employee account.

    Expected request:
    {
        "is_active": false
    }

    Deactivated employees cannot authenticate through
    Django's standard authentication backend.
    """

    permission_classes = [IsSystemAdmin]

    @transaction.atomic
    def patch(self, request, *args, **kwargs):

        employee_id = kwargs.get("pk")

        # Validate the is_active field.
        if (
            "is_active" not in request.data
            or not isinstance(request.data["is_active"], bool)
        ):
            return Response(
                {
                    "message": (
                        "Provide is_active as a boolean value."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # Lock employee record during the status update.
            employee = User.objects.select_for_update().get(
                pk=employee_id,
                is_superuser=False,
                profile__isnull=False,
            )

        except User.DoesNotExist:
            return Response(
                {"message": "Employee not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        # Update employee account status.
        employee.is_active = request.data["is_active"]

        employee.save(
            update_fields=["is_active"]
        )

        # Return updated employee status.
        return Response(
            {
                "message": (
                    "Employee activated successfully."
                    if employee.is_active
                    else "Employee deactivated successfully."
                ),
                "employee_id": employee.id,
                "username": employee.username,
                "is_active": employee.is_active,
            },
            status=status.HTTP_200_OK
        )


# ============================================================
# 5. EMPLOYEE LOGIN API
# ============================================================

class EmployeeLoginAPIView(TokenObtainPairView):
    """
    Employee login using JWT authentication.

    Custom serializer includes employee profile information
    and must_change_password in the token response.
    """

    serializer_class = EmployeeTokenObtainPairSerializer


# ============================================================
# 6. EMPLOYEE PASSWORD CHANGE API
# ============================================================

class EmployeePasswordChangeAPIView(generics.GenericAPIView):
    """
    Authenticated employees can change their own passwords.
    """

    serializer_class = EmployeePasswordChangeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):

        user = request.user

        # Admin does not use this employee endpoint.
        if user.is_superuser:
            raise PermissionDenied(
                "System Admin does not need this password-change endpoint."
            )

        # Ensure employee profile exists.
        if not hasattr(user, "profile"):
            raise PermissionDenied(
                "Employee profile not found."
            )

        # Validate old and new passwords.
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Hash the new password using Django.
        user.set_password(
            serializer.validated_data["new_password"]
        )

        user.save(
            update_fields=["password"]
        )

        # Mark first-login password change as completed.
        user.profile.must_change_password = False

        user.profile.save(
            update_fields=["must_change_password"]
        )

        return Response(
            {
                "message": "Password changed successfully.",
                "must_change_password": False,
            },
            status=status.HTTP_200_OK
        )


# ============================================================
# 7. ADMIN EMPLOYEE PASSWORD RESET API
# ============================================================

class EmployeePasswordResetAPIView(generics.GenericAPIView):
    """
    Admin resets an employee's forgotten password.

    A new temporary password is generated.
    Employee must change it during the next login.
    """

    permission_classes = [IsSystemAdmin]

    @transaction.atomic
    def post(self, request, *args, **kwargs):

        employee_id = kwargs.get("pk")

        try:
            # Lock employee record during password reset.
            employee = User.objects.select_for_update().get(
                pk=employee_id,
                is_superuser=False,
            )

        except User.DoesNotExist:
            return Response(
                {"message": "Employee not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        # Ensure employee profile exists.
        if not hasattr(employee, "profile"):
            return Response(
                {"message": "Employee profile not found."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Generate a secure temporary password.
        temporary_password = generate_temporary_password()

        # Store only the hashed password.
        employee.set_password(temporary_password)

        employee.save(
            update_fields=["password"]
        )

        # Force password change on next login.
        employee.profile.must_change_password = True

        employee.profile.save(
            update_fields=["must_change_password"]
        )

        # Return temporary password to Admin only.
        return Response(
            {
                "message": "Employee password reset successfully.",
                "employee_id": employee.id,
                "username": employee.username,
                "temporary_password": temporary_password,
                "must_change_password": True,
            },
            status=status.HTTP_200_OK
        )
