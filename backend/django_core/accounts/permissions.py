
# ============================================================
# IMPORTS
# ============================================================

from rest_framework.permissions import BasePermission


# ============================================================
# EMPLOYEE PASSWORD CHANGE PERMISSION
# ============================================================

class HasChangedPassword(BasePermission):
    """
    Allows API access only when:

    1. The user is authenticated.
    2. The user is a Django superuser OR
       the employee has an associated profile.
    3. The employee has changed their temporary password.

    Admin does not require an employee password change.
    """

    def has_permission(self, request, view):

        # Get the currently authenticated user.
        user = request.user

        # Reject unauthenticated users.
        if not user or not user.is_authenticated:
            return False

        # Admin can access protected APIs.
        if user.is_superuser:
            return True

        # Reject employees without a profile.
        if not hasattr(user, "profile"):
            return False

        # Reject employees who must still change
        # their temporary password.
        return not user.profile.must_change_password
