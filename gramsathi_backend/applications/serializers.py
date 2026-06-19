"""
Application Serializers
=======================
- ApplicationCreateSerializer: validates input, hashes Aadhaar, creates villager + application
- ApplicationStatusSerializer: for admin status updates
- ApplicationListSerializer: for reading application data
"""
import hashlib
import re
from rest_framework import serializers
from .models import Application
from users.models import Villager
from schemes.models import Scheme


class ApplicationListSerializer(serializers.ModelSerializer):
    """Read serializer for listing applications."""
    villager_name = serializers.CharField(source='villager.name', read_only=True)
    villager_phone = serializers.CharField(source='villager.phone', read_only=True)
    scheme_name = serializers.CharField(source='scheme.name', read_only=True)

    class Meta:
        model = Application
        fields = [
            'id', 'tracking_id', 'villager_name', 'villager_phone',
            'scheme_name', 'status', 'remarks', 'extra_data', 'created_at', 'updated_at'
        ]


class ApplicationCreateSerializer(serializers.Serializer):
    """
    Create an application: accepts raw villager info + scheme.
    Aadhaar is hashed here at serializer level (never in model.save).
    Prevents double-hashing by checking if input is already a 64-char hex.
    """
    # Villager fields
    name = serializers.CharField(max_length=200, help_text="Villager's full name")
    phone = serializers.CharField(max_length=10, help_text="10-digit mobile number")
    aadhaar = serializers.CharField(
        max_length=64,
        write_only=True,
        help_text="12-digit Aadhaar number (will be hashed)"
    )
    village = serializers.CharField(max_length=200, required=False, default="")

    # Application fields
    scheme_id = serializers.IntegerField(help_text="ID of the scheme to apply for")
    extra_data = serializers.JSONField(required=False, default=dict, help_text="Scheme-specific metadata")

    def validate_phone(self, value):
        """Validate 10-digit Indian mobile number."""
        if not re.match(r'^[6-9]\d{9}$', value):
            raise serializers.ValidationError(
                "Phone must be a valid 10-digit Indian mobile number starting with 6-9."
            )
        return value

    def validate_aadhaar(self, value):
        """
        Validate and hash Aadhaar number.
        - If already 64-char hex → already hashed, skip
        - Otherwise must be exactly 12 digits → hash with SHA-256
        """
        if re.match(r'^[a-f0-9]{64}$', value):
            return value  # Already hashed

        if not re.match(r'^\d{12}$', value):
            raise serializers.ValidationError("Aadhaar must be exactly 12 digits.")

        return hashlib.sha256(value.encode('utf-8')).hexdigest()

    def validate_scheme_id(self, value):
        """Ensure scheme exists and is active."""
        if not Scheme.objects.filter(id=value, is_active=True).exists():
            raise serializers.ValidationError("Invalid or inactive scheme.")
        return value

    def create(self, validated_data):
        """
        Service-layer logic:
        1. Get or create villager (by hashed Aadhaar)
        2. Create application
        """
        # Get or create villager
        villager, _ = Villager.objects.get_or_create(
            hashed_aadhaar=validated_data['aadhaar'],
            defaults={
                'name': validated_data['name'],
                'phone': validated_data['phone'],
                'village': validated_data.get('village', ''),
            }
        )

        # Create the application
        scheme = Scheme.objects.get(id=validated_data['scheme_id'])
        application = Application.objects.create(
            villager=villager,
            scheme=scheme,
            status=Application.Status.PENDING,
            extra_data=validated_data.get('extra_data', {}),
        )

        return application


class ApplicationStatusUpdateSerializer(serializers.Serializer):
    """Admin serializer for updating application status."""
    status = serializers.ChoiceField(
        choices=Application.Status.choices,
        help_text="New status: Pending, Approved, or Rejected"
    )
    remarks = serializers.CharField(
        required=False,
        default="",
        help_text="Admin remarks / reason"
    )
