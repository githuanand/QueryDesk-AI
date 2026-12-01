
# ============================================================
# IMPORTS
# ============================================================

# Get the configured Django User model.
from django.contrib.auth import get_user_model

# Database transaction support.
from django.db import transaction

# Django password validation.
from django.contrib.auth.password_validation import validate_password

# Django REST Framework serializers.
from rest_framework import serializers

# Secure random password generation.
import secrets
import string

# Employee profile model.
from .models import UserProfile


# Get the configured User model.
User = get_user_model()


# ============================================================
# 1. SECURE TEMPORARY PASSWORD GENERATOR
# ============================================================

def generate_temporary_password():
    """
    Generates a secure temporary password.

    Requirements:
    - At least one uppercase character.
    - At least one lowercase character.
    - At least one digit.
    - At least one special character.
    - Total length: 16 characters.
    """

    # Define character categories.
    uppercase = string.ascii_uppercase
    lowercase = string.ascii_lowercase
    digits = string.digits
    symbols = "!@#$%&*"

    # Guarantee one character from every category.
    password_characters = [
        secrets.choice(uppercase),
        secrets.choice(lowercase),
        secrets.choice(digits),
        secrets.choice(symbols),
    ]

    # Combine all allowed characters.
    all_characters = uppercase + lowercase + digits + symbols

    # Add 12 additional secure random characters.
    password_characters.extend(
        secrets.choice(all_characters)
        for _ in range(12)
    )

    # Securely shuffle the characters.
    secrets.SystemRandom().shuffle(password_characters)

    # Return the generated password.
    return "".join(password_characters)


# ============================================================
# 2. EMPLOYEE CREATION SERIALIZER
# ============================================================

class EmployeeCreateSerializer(serializers.ModelSerializer):
    """
    Creates an employee account and associated UserProfile.

    Admin can create:
    - Support Agent
    - IT Team

    A temporary password is generated automatically.
    """

    # Employee contact number.
    phone = serializers.CharField(
        required=False,
        allow_blank=True
    )

    # Employee department.
    department = serializers.CharField(
        required=False,
        allow_blank=True
    )

    # Employee role.
    role = serializers.ChoiceField(
        choices=UserProfile.Role.choices,
        write_only=True,
        required=True
    )

    class Meta:
        model = User

        fields = [
            "username",
            "email",
            "first_name",
            "last_name",
            "phone",
            "department",
            "role",
        ]

    @transaction.atomic
    def create(self, validated_data):
        """
        Creates Django User and UserProfile together.

        If profile creation fails, the database transaction
        rolls back the employee creation as well.
        """

        # Extract profile-specific information.
        phone = validated_data.pop("phone", "")
        department = validated_data.pop("department", "")
        role = validated_data.pop("role")

        # Generate temporary password.
        temporary_password = generate_temporary_password()

        # Create employee using Django's password hashing.
        user = User.objects.create_user(
            password=temporary_password,
            **validated_data
        )

        # Create associated employee profile.
        UserProfile.objects.create(
            user=user,
            role=role,
            phone=phone,
            department=department,
            must_change_password=True
        )

        # Keep temporary password available for the API response.
        # This is not a database field.
        user._temporary_password = temporary_password

        return user


# ============================================================
# 3. EMPLOYEE PASSWORD CHANGE SERIALIZER
# ============================================================

class EmployeePasswordChangeSerializer(serializers.Serializer):
    """
    Validates an employee's old and new passwords.

    Passwords are never stored as plaintext.
    """

    # Current password.
    old_password = serializers.CharField(
        write_only=True,
        required=True,
        trim_whitespace=False
    )

    # New permanent password.
    new_password = serializers.CharField(
        write_only=True,
        required=True,
        min_length=8,
        trim_whitespace=False
    )

    def validate_new_password(self, value):
        """
        Applies Django's configured password validators.
        """

        user = self.context["request"].user

        validate_password(value, user)

        return value

    def validate(self, attrs):
        """
        Verifies current password and prevents password reuse.
        """

        user = self.context["request"].user

        # Verify the current password.
        if not user.check_password(attrs["old_password"]):
            raise serializers.ValidationError({
                "old_password": "Current password is incorrect."
            })

        # Prevent reusing the existing password.
        if attrs["old_password"] == attrs["new_password"]:
            raise serializers.ValidationError({
                "new_password": "New password must be different."
            })

        return attrs
