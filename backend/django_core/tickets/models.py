
# Import UUID for generating unique ticket numbers
import uuid

# Import Django model tools
from django.db import models

# Import Django's configured User model reference
from django.conf import settings


# Customer information model
class Customer(models.Model):

    # Customer's full name
    full_name = models.CharField(max_length=150)

    # Customer's email address
    email = models.EmailField(blank=True)

    # Customer's contact number
    phone = models.CharField(max_length=20)

    # Customer's company (optional)
    company = models.CharField(max_length=150, blank=True)

    # Record creation timestamp
    created_at = models.DateTimeField(auto_now_add=True)

    # Record last update timestamp
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.full_name} - {self.phone}"


# Customer support ticket model
class Ticket(models.Model):

    # Ticket status options
    class Status(models.TextChoices):
        OPEN = "OPEN", "Open"
        ASSIGNED = "ASSIGNED", "Assigned"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        RESOLVED = "RESOLVED", "Resolved"
        CLOSED = "CLOSED", "Closed"

    # Ticket priority options
    class Priority(models.TextChoices):
        LOW = "LOW", "Low"
        MEDIUM = "MEDIUM", "Medium"
        HIGH = "HIGH", "High"
        CRITICAL = "CRITICAL", "Critical"

    # Ticket category options
    class Category(models.TextChoices):
        HARDWARE = "HARDWARE", "Hardware"
        SOFTWARE = "SOFTWARE", "Software"
        NETWORK = "NETWORK", "Network"
        ACCESS = "ACCESS", "Access"
        EMAIL = "EMAIL", "Email"
        OTHER = "OTHER", "Other"

    # Generate a unique ticket number
    ticket_number = models.CharField(
        max_length=20,
        unique=True,
        editable=False
    )

    # Customer who reported the problem
    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name="tickets"
    )

    # Employee who created the ticket
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_tickets"
    )

    # IT employee responsible for resolving the ticket
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_tickets"
    )

    # Ticket subject
    subject = models.CharField(max_length=200)

    # Detailed description of the customer issue
    description = models.TextField()

    # Ticket category
    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.OTHER
    )

    # Ticket priority
    priority = models.CharField(
        max_length=20,
        choices=Priority.choices,
        default=Priority.MEDIUM
    )

    # Current ticket status
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.OPEN
    )

    # AI-generated classification information
    ai_category = models.CharField(max_length=50, blank=True)
    ai_priority = models.CharField(max_length=20, blank=True)
    ai_department = models.CharField(max_length=100, blank=True)
    ai_summary = models.TextField(blank=True)

    # AI confidence score (0 to 1)
    ai_confidence = models.FloatField(
        null=True,
        blank=True
    )

    # Resolution details entered by IT Team
    resolution_notes = models.TextField(blank=True)

    # Ticket creation timestamp
    created_at = models.DateTimeField(auto_now_add=True)

    # Ticket last update timestamp
    updated_at = models.DateTimeField(auto_now=True)

    # Ticket resolution timestamp
    resolved_at = models.DateTimeField(
        null=True,
        blank=True
    )

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):

        # Generate ticket number when a ticket is first created
        if not self.ticket_number:
            self.ticket_number = (
                f"QD-{uuid.uuid4().hex[:10].upper()}"
            )

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.ticket_number} - {self.subject}"
