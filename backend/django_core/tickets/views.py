
import logging

import httpx

from django.conf import settings
from django.utils import timezone

from rest_framework import generics, permissions
from rest_framework.exceptions import PermissionDenied

from accounts.models import UserProfile
from accounts.permissions import HasChangedPassword

from .models import Customer, Ticket
from .serializers import CustomerSerializer, TicketSerializer


logger = logging.getLogger(__name__)


# ============================================================
# 1. AI TICKET ANALYSIS HELPER
# ============================================================

def analyze_ticket_with_ai(ticket):
    """
    Sends ticket information to the FastAPI AI service.

    Returns:
        AI response dictionary if successful.
        None if the AI service is unavailable or fails.
    """

    ai_service_url = getattr(
        settings,
        "AI_SERVICE_URL",
        "http://127.0.0.1:8001",
    ).rstrip("/")

    endpoint = f"{ai_service_url}/api/v1/analyze-ticket"

    payload = {
        "subject": ticket.subject,
        "description": ticket.description,
    }

    try:
        response = httpx.post(
            endpoint,
            json=payload,
            timeout=20.0,
        )

        response.raise_for_status()

        ai_result = response.json()

        logger.info(
            "AI analysis successful for ticket %s",
            ticket.ticket_number,
        )

        return ai_result

    except httpx.TimeoutException:
        logger.warning(
            "AI service timed out for ticket %s",
            ticket.ticket_number,
        )

    except httpx.HTTPStatusError as error:
        logger.error(
            "AI service returned HTTP %s for ticket %s",
            error.response.status_code,
            ticket.ticket_number,
        )

    except httpx.RequestError:
        logger.exception(
            "Could not connect to AI service for ticket %s",
            ticket.ticket_number,
        )

    except (ValueError, TypeError):
        logger.exception(
            "Invalid AI response for ticket %s",
            ticket.ticket_number,
        )

    return None


# ============================================================
# 2. SUPPORT AGENT PERMISSION
# ============================================================

class IsSupportAgent(permissions.BasePermission):
    """
    Allows access only to:
    - Django Admin (superuser)
    - Support Agent
    """

    def has_permission(self, request, view):
        user = request.user

        if not user or not user.is_authenticated:
            return False

        if user.is_superuser:
            return True

        return (
            hasattr(user, "profile")
            and user.profile.role == UserProfile.Role.SUPPORT_AGENT
        )


# ============================================================
# 3. SUPPORT AGENT OR IT TEAM PERMISSION
# ============================================================

class IsSupportAgentOrIT(permissions.BasePermission):
    """
    Allows access only to:
    - Admin
    - Support Agent
    - IT Team
    """

    def has_permission(self, request, view):
        user = request.user

        if not user or not user.is_authenticated:
            return False

        if user.is_superuser:
            return True

        return (
            hasattr(user, "profile")
            and user.profile.role in [
                UserProfile.Role.SUPPORT_AGENT,
                UserProfile.Role.IT_TEAM,
            ]
        )


# ============================================================
# 4. TICKET LIST AND CREATE PERMISSION
# ============================================================

class TicketListPermission(permissions.BasePermission):
    """
    GET:
        Admin, Support Agent and IT Team.

    POST:
        Admin and Support Agent only.
    """

    def has_permission(self, request, view):
        user = request.user

        if not user or not user.is_authenticated:
            return False

        if user.is_superuser:
            return True

        if not hasattr(user, "profile"):
            return False

        role = user.profile.role

        if request.method == "POST":
            return role == UserProfile.Role.SUPPORT_AGENT

        if request.method in permissions.SAFE_METHODS:
            return role in [
                UserProfile.Role.SUPPORT_AGENT,
                UserProfile.Role.IT_TEAM,
            ]

        return False


# ============================================================
# 5. CUSTOMER LIST AND CREATE API
# ============================================================

class CustomerListCreateAPIView(generics.ListCreateAPIView):
    """
    Support Agent can:
    - Create customers.
    - View customer records.

    Admin can also access this API.
    """

    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer

    permission_classes = [
        HasChangedPassword,
        IsSupportAgent,
    ]


# ============================================================
# 6. TICKET LIST AND CREATE API
# ============================================================

class TicketListCreateAPIView(generics.ListCreateAPIView):
    """
    Admin:
        Can view all tickets.

    Support Agent:
        Can view tickets created by them.

    IT Team:
        Can view tickets assigned to them.

    Ticket creation automatically triggers AI analysis.
    """

    serializer_class = TicketSerializer

    permission_classes = [
        HasChangedPassword,
        TicketListPermission,
    ]

    def get_queryset(self):
        user = self.request.user

        tickets = Ticket.objects.select_related(
            "customer",
            "created_by",
            "assigned_to",
        )

        if user.is_superuser:
            return tickets.all()

        if user.profile.role == UserProfile.Role.SUPPORT_AGENT:
            return tickets.filter(created_by=user)

        return tickets.filter(assigned_to=user)

    def perform_create(self, serializer):
        """
        1. Create ticket in Django/PostgreSQL.
        2. Send ticket details to FastAPI.
        3. Save returned AI fields in PostgreSQL.

        If AI fails, the original ticket remains created.
        """

        ticket = serializer.save(
            created_by=self.request.user,
            status=Ticket.Status.OPEN,
        )

        ai_result = analyze_ticket_with_ai(ticket)

        if not ai_result:
            logger.warning(
                "Ticket %s created without AI analysis.",
                ticket.ticket_number,
            )
            return

        # Store AI-generated fields.
        ticket.ai_category = ai_result.get("category")
        ticket.ai_priority = ai_result.get("priority")
        ticket.ai_department = ai_result.get("department")
        ticket.ai_summary = ai_result.get("summary")
        ticket.ai_confidence = ai_result.get("confidence")

        ticket.save(
            update_fields=[
                "ai_category",
                "ai_priority",
                "ai_department",
                "ai_summary",
                "ai_confidence",
            ]
        )

        logger.info(
            "AI results saved for ticket %s",
            ticket.ticket_number,
        )


# ============================================================
# 7. TICKET DETAIL, UPDATE AND LIFECYCLE API
# ============================================================

class TicketDetailAPIView(generics.RetrieveUpdateAPIView):
    """
    Admin:
        Can manage all tickets.

    Support Agent:
        Can edit ticket details, assign IT employees,
        and close resolved tickets.

    IT Team:
        Can update ticket status and resolution notes.
    """

    serializer_class = TicketSerializer

    permission_classes = [
        HasChangedPassword,
        IsSupportAgentOrIT,
    ]

    def get_queryset(self):
        user = self.request.user

        tickets = Ticket.objects.select_related(
            "customer",
            "created_by",
            "assigned_to",
        )

        if user.is_superuser:
            return tickets.all()

        if user.profile.role == UserProfile.Role.SUPPORT_AGENT:
            return tickets.filter(created_by=user)

        return tickets.filter(assigned_to=user)

    def perform_update(self, serializer):
        """
        Enforces role-based ticket update rules
        and manages the ticket lifecycle.
        """

        user = self.request.user
        ticket = self.get_object()

        role = (
            user.profile.role
            if not user.is_superuser
            else "ADMIN"
        )

        submitted_fields = set(self.request.data.keys())

        # ----------------------------------------------------
        # SUPPORT AGENT RULES
        # ----------------------------------------------------

        if role == UserProfile.Role.SUPPORT_AGENT:

            allowed_fields = {
                "customer",
                "subject",
                "description",
                "category",
                "priority",
                "assigned_to",
                "status",
            }

            if not submitted_fields.issubset(allowed_fields):
                raise PermissionDenied(
                    "Support Agents cannot update these fields."
                )

            # Support Agent can close only resolved tickets.
            if "status" in submitted_fields:

                if submitted_fields != {"status"}:
                    raise PermissionDenied(
                        "Update ticket status separately."
                    )

                if (
                    ticket.status != Ticket.Status.RESOLVED
                    or self.request.data.get("status")
                    != Ticket.Status.CLOSED
                ):
                    raise PermissionDenied(
                        "Support Agents can only close resolved tickets."
                    )

                serializer.save()
                return

            # Assigning an IT employee changes status to ASSIGNED.
            if "assigned_to" in serializer.validated_data:

                assigned_user = serializer.validated_data["assigned_to"]

                if assigned_user is not None:
                    serializer.save(
                        status=Ticket.Status.ASSIGNED
                    )
                    return

        # ----------------------------------------------------
        # IT TEAM RULES
        # ----------------------------------------------------

        elif role == UserProfile.Role.IT_TEAM:

            allowed_fields = {
                "status",
                "resolution_notes",
            }

            if not submitted_fields.issubset(allowed_fields):
                raise PermissionDenied(
                    "IT Team can only update status and resolution notes."
                )

            new_status = serializer.validated_data.get("status")

            if new_status not in (
                None,
                Ticket.Status.IN_PROGRESS,
                Ticket.Status.RESOLVED,
            ):
                raise PermissionDenied(
                    "IT Team can only move tickets to "
                    "IN_PROGRESS or RESOLVED."
                )

        # ----------------------------------------------------
        # SAVE TICKET AND RESOLUTION TIMESTAMP
        # ----------------------------------------------------

        new_status = serializer.validated_data.get("status")

        if new_status == Ticket.Status.RESOLVED:

            serializer.save(
                resolved_at=timezone.now()
            )

        elif new_status is not None:

            serializer.save(
                resolved_at=None
            )

        else:

            serializer.save()
