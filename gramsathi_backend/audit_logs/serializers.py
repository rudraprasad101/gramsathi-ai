from rest_framework import serializers
from .models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    """Read-only serializer for audit log entries."""
    tracking_id = serializers.UUIDField(source='application.tracking_id', read_only=True)
    villager_name = serializers.CharField(source='application.villager.name', read_only=True)

    class Meta:
        model = AuditLog
        fields = [
            'id', 'tracking_id', 'villager_name', 'admin_user',
            'action', 'old_status', 'new_status', 'timestamp'
        ]
