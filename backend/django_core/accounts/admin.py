
# Import Django Admin functionality
from django.contrib import admin

# Import the UserProfile model
from .models import UserProfile


# Customize how employee profiles appear in Django Admin
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):

    # Display these columns in the employee list
    list_display = (
        "user",
        "role",
        "department",
        "phone",
        "created_at",
    )

    # Add filters for quickly finding employees
    list_filter = (
        "role",
        "department",
    )

    # Enable searching by username, phone and department
    search_fields = (
        "user__username",
        "user__email",
        "phone",
        "department",
    )

    # Make employee role and department editable in the list
    list_editable = (
        "role",
        "department",
    )

    # Show newest employee profiles first
    ordering = ("-created_at",)
