
# Import Django's model functionality
from django.db import models

# Import the configured Django User model reference
from django.conf import settings


# Create a profile model to store employee information
class UserProfile(models.Model):

    # Define the roles available in our customer support system
    class Role(models.TextChoices):
        SUPPORT_AGENT = "SUPPORT_AGENT", "Support Agent"
        IT_TEAM = "IT_TEAM", "IT Team"

    # Connect each employee profile to one Django User account
    # OneToOneField ensures one profile per user
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile"
    )

    # Store the employee's role in the organization
    role = models.CharField(
        max_length=20,
        choices=Role.choices
    )

    # Store the employee's contact number
    phone = models.CharField(
        max_length=15,
        blank=True
    )

    # Store the employee's department
    department = models.CharField(
        max_length=100,
        blank=True
    )

    # Require employees to change their temporary password
    # after their first login
    must_change_password = models.BooleanField(
        default=True
    )

    # Automatically store profile creation date and time
    created_at = models.DateTimeField(auto_now_add=True)

    # Automatically update profile modification date and time
    updated_at = models.DateTimeField(auto_now=True)

    # Display username and role in Django Admin
    def __str__(self):
        return f"{self.user.username} - {self.role}"
