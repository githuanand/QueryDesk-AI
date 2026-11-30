
# Import Django's built-in User model
from django.contrib.auth.models import User

# Import Django database transaction support
from django.db import transaction

# Import Django password validation
from django.contrib.auth.password_validation import validate_password

# Import Django REST Framework serializer tools
from rest_framework import serializers

# Import secure random password generation tools
import secrets
import string

# Import our custom employee profile model
from .models import UserProfile


# Generate a secure temporary password
def generate_temporary_password():

    # Define allowed password character categories
    uppercase = string.ascii_uppercase
    lowercase = string.ascii_lowercase
    digits = string.digits
    symbols = "!@#$%&*"

    # Guarantee at least one character from each category
    password_characters = [
        secrets.choice(uppercase),
        secrets.choice(lowercase),
        secrets.choice(digits),
        secrets.choice(symbols),
    ]

    # Combine all allowed characters
    all_characters = uppercase + lowercase + digits + symbols

    # Add 12 additional secure random characters
    password_characters.extend(
        secrets.choice(all_characters) for _ in range(12)
    )

    # Securely shuffle the generated characters
    secrets.SystemRandom().shuffle(password_characters)

    # Return the temporary password
    return "".join(password_characters)


# Serializer for creating employee accounts
class EmployeeCreateSerializer(serializers.ModelSerializer):

    # Accept employee contact number
    phone = serializers.CharField(
        required=False,
        allow_blank=True
    )

    # Accept employee department
    department = serializers.CharField(
        required=False,
        allow_blank=True
    )

    # Accept only valid employee roles
    role = serializers.ChoiceField(
        choices=UserProfile.Role.choices,
        write_only=True,
        required=True
    )

    class Meta:

        # Connect serializer to Django User model
        model = User

        # Define accepted employee information
        fields = [
            "username",
            "email",
            "first_name",
            "last_name",
            "phone",
            "department",
            "role",
        ]

    # Create employee account and associated profile
    @transaction.atomic
    def create(self, validated_data):

        # Extract employee profile information
        phone = validated_data.pop("phone", "")
        department = validated_data.pop("department", "")
        role = validated_data.pop("role")

        # Generate a secure temporary password
        temporary_password = generate_temporary_password()

        # Create Django user with securely hashed password
        user = User.objects.create_user(
            password=temporary_password,
            **validated_data
        )

        # Create employee profile
        UserProfile.objects.create(
            user=user,
            role=role,
            phone=phone,
            department=department,
            must_change_password=True
        )

        # Keep temporary password available for the creation response
        # This value is not stored as a database field
        user._temporary_password = temporary_password

        return user


# Serializer for changing an employee's password
class EmployeePasswordChangeSerializer(serializers.Serializer):

    # Accept current temporary password
    old_password = serializers.CharField(
        write_only=True,
        required=True
    )

    # Accept new permanent password
    new_password = serializers.CharField(
        write_only=True,
        required=True,
        min_length=8
    )

    # Validate new password using Django password validators
    def validate_new_password(self, value):

        # Get the authenticated employee
        user = self.context["request"].user

        # Apply configured Django password validation
        validate_password(value, user)

        return value

    # Validate current password and prevent password reuse
    def validate(self, attrs):

        # Get the authenticated employee
        user = self.context["request"].user

        # Verify the current password
        if not user.check_password(attrs["old_password"]):
            raise serializers.ValidationError({
                "old_password": "Current password is incorrect."
            })

        # Prevent reusing the current password
        if attrs["old_password"] == attrs["new_password"]:
            raise serializers.ValidationError({
                "new_password": "New password must be different."
            })

        return attrs
