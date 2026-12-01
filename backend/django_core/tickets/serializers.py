
# ============================================================
# IMPORTS
# ============================================================

from rest_framework import serializers

# Employee role information.
from accounts.models import UserProfile

# Customer and Ticket database models.
from .models import Customer, Ticket


# ============================================================
# 1. CUSTOMER SERIALIZER
# ============================================================

class CustomerSerializer(serializers.ModelSerializer):
    """
    Converts Customer model objects into JSON responses
    and validates incoming customer information.

    Used by Support Agent and Admin APIs.
    """

    class Meta:
        model = Customer

        # Fields exposed through the Customer API.
        fields = [
            "id",
            "full_name",
            "email",
            "phone",
            "company",
            "created_at",
            "updated_at",
        ]

        # These fields are generated automatically.
        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]


# ============================================================
# 2. TICKET SERIALIZER
# ============================================================

class TicketSerializer(serializers.ModelSerializer):
    """
    Converts Ticket model objects into JSON responses.

    Handles:
    - Ticket creation.
    - Ticket information retrieval.
    - Ticket updates.
    - IT Team assignment.
    - Ticket status and resolution information.

    Role-based update restrictions are additionally
    enforced inside tickets/views.py.
    """

    # Display the username of the employee who created the ticket.
    created_by_username = serializers.CharField(
        source="created_by.username",
        read_only=True
    )

    # Display the username of the assigned IT employee.
    # Returns null when no employee has been assigned.
    assigned_to_username = serializers.CharField(
        source="assigned_to.username",
        read_only=True,
        allow_null=True
    )

    class Meta:
        model = Ticket

        # Fields exposed through the Ticket API.
        fields = [
            "id",
            "ticket_number",

            # Customer information.
            "customer",

            # Ticket ownership and assignment.
            "created_by",
            "created_by_username",
            "assigned_to",
            "assigned_to_username",

            # Ticket details.
            "subject",
            "description",
            "category",
            "priority",
            "status",

            # AI-generated information.
            "ai_category",
            "ai_priority",
            "ai_department",
            "ai_summary",
            "ai_confidence",

            # Resolution information.
            "resolution_notes",

            # Automatically managed timestamps.
            "created_at",
            "updated_at",
            "resolved_at",
        ]

        # Fields that employees cannot modify through
        # the normal ticket API.
        read_only_fields = [
            "id",
            "ticket_number",

            # Creator is assigned automatically by the backend.
            "created_by",
            "created_by_username",

            # Username is displayed but not directly editable.
            "assigned_to_username",

            # AI fields will be populated by our future
            # FastAPI + Groq integration through the backend.
            "ai_category",
            "ai_priority",
            "ai_department",
            "ai_summary",
            "ai_confidence",

            # Timestamps are managed by Django.
            "created_at",
            "updated_at",
            "resolved_at",
        ]

    # --------------------------------------------------------
    # 3. IT TEAM ASSIGNMENT VALIDATION
    # --------------------------------------------------------

    def validate_assigned_to(self, user):
        """
        Ensures that tickets are assigned only to active
        IT Team employees.

        Support Agent cannot assign tickets to:
        - Another Support Agent.
        - Admin.
        - Employees without a profile.
        - Inactive employees.
        """

        # Allow an empty assignment when unassigning a ticket.
        if user is None:
            return user

        # Employee must have an associated profile.
        if not hasattr(user, "profile"):
            raise serializers.ValidationError(
                "This employee does not have a profile."
            )

        # Only IT Team employees can receive tickets.
        if user.profile.role != UserProfile.Role.IT_TEAM:
            raise serializers.ValidationError(
                "Tickets can only be assigned to IT Team employees."
            )

        # Inactive employees cannot receive new assignments.
        if not user.is_active:
            raise serializers.ValidationError(
                "Cannot assign a ticket to an inactive employee."
            )

        return user
