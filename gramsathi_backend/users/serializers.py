"""
Villager Serializers
====================
Handles Aadhaar hashing at serializer level with validation:
- 12-digit Aadhaar format check
- Double-hash prevention (checks if input is already 64-char hex)
- 10-digit phone validation
"""
import hashlib
import re
from rest_framework import serializers
from .models import Villager


class VillagerSerializer(serializers.ModelSerializer):
    """Read-only serializer for listing villagers (hashed Aadhaar hidden)."""

    class Meta:
        model = Villager
        fields = ['id', 'name', 'phone', 'village', 'created_at']


class VillagerCreateSerializer(serializers.Serializer):
    """
    Serializer for creating a villager.
    Aadhaar is accepted as raw 12-digit number, validated, and hashed here.
    """
    name = serializers.CharField(max_length=200)
    phone = serializers.CharField(max_length=10)
    aadhaar = serializers.CharField(max_length=12, write_only=True)
    village = serializers.CharField(max_length=200, required=False, default="")

    def validate_phone(self, value):
        """Ensure phone is a valid 10-digit Indian mobile number."""
        if not re.match(r'^[6-9]\d{9}$', value):
            raise serializers.ValidationError(
                "Phone must be a valid 10-digit Indian mobile number starting with 6-9."
            )
        return value

    def validate_aadhaar(self, value):
        """
        Validate and hash Aadhaar:
        - Must be exactly 12 digits
        - If already a 64-char hex string (already hashed), skip re-hashing
        """
        # Check if already hashed (64-char hex = SHA-256 output)
        if re.match(r'^[a-f0-9]{64}$', value):
            return value  # Already hashed, don't double-hash

        # Validate raw Aadhaar: must be exactly 12 digits
        if not re.match(r'^\d{12}$', value):
            raise serializers.ValidationError(
                "Aadhaar must be exactly 12 digits."
            )

        # Hash using SHA-256
        return hashlib.sha256(value.encode('utf-8')).hexdigest()

    def validate(self, data):
        """Check if a villager with this Aadhaar already exists."""
        hashed = data.get('aadhaar')
        if Villager.objects.filter(hashed_aadhaar=hashed).exists():
            raise serializers.ValidationError({
                "aadhaar": "A villager with this Aadhaar is already registered."
            })
        return data

    def create(self, validated_data):
        """Create villager with the pre-hashed Aadhaar."""
        return Villager.objects.create(
            name=validated_data['name'],
            phone=validated_data['phone'],
            hashed_aadhaar=validated_data['aadhaar'],
            village=validated_data.get('village', ''),
        )
