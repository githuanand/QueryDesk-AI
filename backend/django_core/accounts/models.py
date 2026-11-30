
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
        on_delete=models.CASCADE,  # Delete profile if its user is deleted
        related_name="profile"     # Access profile using user.profile
    )

    # Store the employee's role in the organization
    # Only the roles defined above can be selected
    role = models.CharField(
        max_length=20,
        choices=Role.choices
    )

    # Store the employee's contact number
    # blank=True makes this field optional
    phone = models.CharField(
        max_length=15,
        blank=True
    )

    # Store the department in which the employee works
    # Example: Customer Support, Technical Support
    department = models.CharField(
        max_length=100,
        blank=True
    )

    # Automatically store the profile creation date and time
    created_at = models.DateTimeField(auto_now_add=True)

    # Automatically update the date and time whenever the profile changes
    updated_at = models.DateTimeField(auto_now=True)

    # Display the employee's username and role in Django Admin
    def __str__(self):
        return f"{self.user.username} - {self.role}"
