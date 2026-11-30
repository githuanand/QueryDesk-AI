
# Import Django REST Framework generic API views
from rest_framework import generics, permissions, status

# Import API response functionality
from rest_framework.response import Response

# Import permission exception
from rest_framework.exceptions import PermissionDenied

# Import JWT login view
from rest_framework_simplejwt.views import TokenObtainPairView

# Import employee serializers
from .serializers import (
    EmployeeCreateSerializer,
    EmployeePasswordChangeSerializer,
)

# Import custom JWT serializer
from .token_serializers import EmployeeTokenObtainPairSerializer


# Custom permission for System Admin access
class IsSystemAdmin(permissions.BasePermission):

    def has_permission(self, request, view):

        # Only authenticated superusers can access this API
        return (
            request.user
            and request.user.is_authenticated
            and request.user.is_superuser
        )


# API for creating Support Agent and IT Team accounts
class EmployeeCreateAPIView(generics.CreateAPIView):

    serializer_class = EmployeeCreateSerializer

    # Only System Admin can create employee accounts
    permission_classes = [IsSystemAdmin]

    def create(self, request, *args, **kwargs):

        # Validate incoming employee information
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Create employee account and profile
        user = serializer.save()

        # Return employee information and temporary password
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
                },

                # Show temporary password only at account creation
                "temporary_password": user._temporary_password,

                # Employee must change password on first login
                "must_change_password": user.profile.must_change_password,
            },
            status=status.HTTP_201_CREATED
        )


# Custom JWT login API for employees
class EmployeeLoginAPIView(TokenObtainPairView):

    # Add employee profile information to JWT response
    serializer_class = EmployeeTokenObtainPairSerializer


# API for changing an employee's temporary password
class EmployeePasswordChangeAPIView(generics.GenericAPIView):

    serializer_class = EmployeePasswordChangeSerializer

    # Authenticated employees can change their own password
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):

        # Get the currently authenticated user
        user = request.user

        # System Admin does not use this employee endpoint
        if user.is_superuser:
            raise PermissionDenied(
                "System Admin does not need this password-change endpoint."
            )

        # Ensure the employee has a profile
        if not hasattr(user, "profile"):
            raise PermissionDenied(
                "Employee profile not found."
            )

        # Validate old and new passwords
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Set the new password securely using Django hashing
        user.set_password(
            serializer.validated_data["new_password"]
        )

        # Save only the password field
        user.save(update_fields=["password"])

        # Mark the first-login password change as completed
        user.profile.must_change_password = False

        # Save the updated employee profile
        user.profile.save(
            update_fields=["must_change_password"]
        )

        # Return successful response
        return Response(
            {
                "message": "Password changed successfully.",
                "must_change_password": False,
            },
            status=status.HTTP_200_OK
        )
