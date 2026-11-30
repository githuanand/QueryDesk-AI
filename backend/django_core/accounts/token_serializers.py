
# Import Simple JWT token serializer
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


# Custom JWT serializer for QueryDesk-AI employee login
class EmployeeTokenObtainPairSerializer(TokenObtainPairSerializer):

    # Validate credentials and generate JWT tokens
    def validate(self, attrs):

        # Generate access and refresh tokens after authentication
        data = super().validate(attrs)

        # Get the authenticated employee
        user = self.user

        # System Admin does not require temporary password changes
        if user.is_superuser:
            data["must_change_password"] = False

        else:
            # Ensure the employee has an associated profile
            if not hasattr(user, "profile"):
                from rest_framework.exceptions import AuthenticationFailed
                raise AuthenticationFailed("Employee profile not found.")

            # Return the employee's password-change status
            data["must_change_password"] = (
                user.profile.must_change_password
            )

        # Return JWT tokens and password-change status
        return data
