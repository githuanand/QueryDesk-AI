
from django.contrib import admin
from .models import Customer, Ticket


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = (
        "full_name",
        "email",
        "phone",
        "company",
        "created_at",
    )

    search_fields = (
        "full_name",
        "email",
        "phone",
        "company",
    )

    ordering = ("-created_at",)


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = (
        "ticket_number",
        "subject",
        "customer",
        "category",
        "priority",
        "status",
        "assigned_to",
        "created_at",
    )

    list_filter = (
        "status",
        "priority",
        "category",
        "created_at",
    )

    search_fields = (
        "ticket_number",
        "subject",
        "description",
        "customer__full_name",
        "customer__phone",
    )

    readonly_fields = (
        "ticket_number",
        "created_at",
        "updated_at",
        "ai_category",
        "ai_priority",
        "ai_department",
        "ai_summary",
        "ai_confidence",
    )

    ordering = ("-created_at",)
    list_per_page = 25
