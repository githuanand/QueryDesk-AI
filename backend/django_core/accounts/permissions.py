
# Import Django REST Framework permission tools
from rest_framework.permissions import BasePermission


# Allow access only when employee has changed the temporary password
class HasChangedPassword(BasePermission):

    # Check whether the authenticated employee must change password
    def has_permission(self, request, view):

        # Get the currently authenticated user
        user = request.user

        # Allow access only to authenticated users
        if not user or not user.is_authenticated:
            return False

        # System Admin does not require employee password change
        if user.is_superuser:
            return True

        # Check whether employee profile exists
        if not hasattr(user, "profile"):
            return False

        # Allow access only if password change is complete
        return not user.profile.must_change_password
